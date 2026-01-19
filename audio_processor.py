"""
音频处理模块
从视频中提取音频并进行预处理
"""
import os
import subprocess
import base64
from pathlib import Path


class AudioProcessor:
    """处理视频文件并提取音频"""

    def __init__(self, upload_folder='uploads'):
        self.upload_folder = upload_folder
        Path(upload_folder).mkdir(parents=True, exist_ok=True)

    def extract_audio_from_video(self, video_path: str, output_path: str = None) -> str:
        """
        使用 ffmpeg 从视频中提取音频

        Args:
            video_path: 视频文件路径
            output_path: 输出音频文件路径（可选）

        Returns:
            提取的音频文件路径
        """
        if output_path is None:
            # 自动生成输出路径
            base_name = os.path.splitext(video_path)[0]
            output_path = f"{base_name}.mp3"

        try:
            # 使用 ffmpeg 提取音频
            # -i: 输入文件
            # -vn: 不处理视频
            # -acodec: 音频编码器
            # -ar: 采样率
            # -ac: 音频通道数
            # -y: 覆盖输出文件
            command = [
                'ffmpeg',
                '-i', video_path,
                '-vn',  # 不处理视频
                '-acodec', 'libmp3lame',  # MP3 编码
                '-ar', '44100',  # 采样率 44.1kHz
                '-ac', '2',  # 立体声
                '-b:a', '192k',  # 比特率
                '-y',  # 覆盖已存在的文件
                output_path
            ]

            # 执行命令
            result = subprocess.run(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=300  # 5分钟超时
            )

            if result.returncode != 0:
                raise Exception(f"FFmpeg error: {result.stderr}")

            if not os.path.exists(output_path):
                raise Exception("音频提取失败，输出文件未生成")

            return output_path

        except subprocess.TimeoutExpired:
            raise Exception("音频提取超时")
        except FileNotFoundError:
            raise Exception("FFmpeg 未安装。请安装 ffmpeg: sudo apt-get install ffmpeg")
        except Exception as e:
            raise Exception(f"音频提取失败: {str(e)}")

    def get_audio_base64(self, audio_path: str) -> str:
        """
        将音频文件转换为 base64 编码

        Args:
            audio_path: 音频文件路径

        Returns:
            Base64 编码的音频数据
        """
        with open(audio_path, 'rb') as audio_file:
            audio_data = audio_file.read()
            return base64.b64encode(audio_data).decode('utf-8')

    def get_audio_info(self, audio_path: str) -> dict:
        """
        获取音频文件信息

        Args:
            audio_path: 音频文件路径

        Returns:
            包含音频信息的字典
        """
        try:
            command = [
                'ffprobe',
                '-v', 'error',
                '-show_entries', 'format=duration,size,bit_rate',
                '-show_entries', 'stream=codec_name,sample_rate,channels',
                '-of', 'default=noprint_wrappers=1',
                audio_path
            ]

            result = subprocess.run(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )

            if result.returncode == 0:
                # 解析输出
                info = {}
                for line in result.stdout.split('\n'):
                    if '=' in line:
                        key, value = line.split('=', 1)
                        info[key] = value
                return info
            else:
                return {}

        except Exception:
            return {}

    def cleanup_files(self, *file_paths):
        """
        清理临时文件

        Args:
            *file_paths: 要删除的文件路径
        """
        for file_path in file_paths:
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
            except Exception as e:
                print(f"清理文件失败 {file_path}: {e}")
