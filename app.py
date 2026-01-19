"""
儿童咳嗽分析 Web 应用
主 Flask 应用程序
"""
import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
import traceback

from audio_processor import AudioProcessor
from ai_analyzer import CoughAnalyzer

# 加载环境变量
load_dotenv()

# 初始化 Flask 应用
app = Flask(__name__, static_folder='static', static_url_path='')
CORS(app)

# 配置
app.config['MAX_CONTENT_LENGTH'] = int(os.getenv('MAX_VIDEO_SIZE_MB', 100)) * 1024 * 1024  # 默认100MB
app.config['UPLOAD_FOLDER'] = os.getenv('UPLOAD_FOLDER', 'uploads')
ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv', 'webm', 'flv', 'wmv', 'm4v'}

# 创建上传文件夹
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# 初始化处理器
audio_processor = AudioProcessor(app.config['UPLOAD_FOLDER'])
cough_analyzer = None

try:
    cough_analyzer = CoughAnalyzer()
except ValueError as e:
    print(f"警告: AI 分析器初始化失败 - {e}")
    print("请在 .env 文件中设置 ANTHROPIC_API_KEY")


def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """主页"""
    return send_from_directory('static', 'index.html')


@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查端点"""
    return jsonify({
        'status': 'healthy',
        'ai_available': cough_analyzer is not None
    })


@app.route('/api/analyze', methods=['POST'])
def analyze_cough():
    """
    分析咳嗽视频

    接收视频文件，提取音频，使用 AI 分析
    """
    try:
        # 检查 AI 分析器是否可用
        if cough_analyzer is None:
            return jsonify({
                'success': False,
                'error': 'AI 分析器未初始化。请配置 ANTHROPIC_API_KEY。'
            }), 500

        # 检查是否有文件
        if 'video' not in request.files:
            return jsonify({
                'success': False,
                'error': '未找到视频文件'
            }), 400

        video_file = request.files['video']
        user_description = request.form.get('description', '')

        # 检查文件名
        if video_file.filename == '':
            return jsonify({
                'success': False,
                'error': '未选择文件'
            }), 400

        # 检查文件类型
        if not allowed_file(video_file.filename):
            return jsonify({
                'success': False,
                'error': f'不支持的文件格式。支持的格式: {", ".join(ALLOWED_EXTENSIONS)}'
            }), 400

        # 保存视频文件
        filename = secure_filename(video_file.filename)
        video_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        video_file.save(video_path)

        try:
            # 提取音频
            audio_path = audio_processor.extract_audio_from_video(video_path)

            # 获取音频信息
            audio_info = audio_processor.get_audio_info(audio_path)

            # 使用 AI 分析
            analysis_result = cough_analyzer.analyze_cough_with_details(
                audio_info=audio_info,
                user_description=user_description
            )

            # 清理临时文件
            audio_processor.cleanup_files(video_path, audio_path)

            if analysis_result['success']:
                return jsonify({
                    'success': True,
                    'analysis': analysis_result['analysis'],
                    'disclaimer': analysis_result['disclaimer'],
                    'audio_info': audio_info
                })
            else:
                return jsonify({
                    'success': False,
                    'error': analysis_result.get('error', '分析失败')
                }), 500

        except Exception as e:
            # 清理文件
            audio_processor.cleanup_files(video_path, audio_path if 'audio_path' in locals() else None)
            raise e

    except Exception as e:
        error_message = str(e)
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': f'处理失败: {error_message}'
        }), 500


@app.route('/api/quick-advice', methods=['POST'])
def quick_advice():
    """
    基于症状快速提供建议
    """
    try:
        if cough_analyzer is None:
            return jsonify({
                'success': False,
                'error': 'AI 分析器未初始化'
            }), 500

        data = request.get_json()
        symptoms = data.get('symptoms', [])

        if not symptoms:
            return jsonify({
                'success': False,
                'error': '请提供症状列表'
            }), 400

        result = cough_analyzer.get_quick_advice(symptoms)

        return jsonify(result)

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.errorhandler(413)
def too_large(e):
    """文件太大错误处理"""
    return jsonify({
        'success': False,
        'error': f'文件太大，最大允许 {app.config["MAX_CONTENT_LENGTH"] / (1024*1024):.0f} MB'
    }), 413


@app.errorhandler(500)
def internal_error(e):
    """服务器错误处理"""
    return jsonify({
        'success': False,
        'error': '服务器内部错误'
    }), 500


if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'

    print(f"""
╔═══════════════════════════════════════════════════════════╗
║      儿童咳嗽分析系统 - Cough Analysis System           ║
╚═══════════════════════════════════════════════════════════╝

🚀 服务器启动中...
📡 访问地址: http://localhost:{port}
🤖 AI 状态: {'✓ 已启用' if cough_analyzer else '✗ 未配置'}

⚠️  重要提醒：本系统仅供参考，不能替代专业医疗诊断
    """)

    app.run(host='0.0.0.0', port=port, debug=debug)
