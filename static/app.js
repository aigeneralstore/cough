// 儿童咳嗽分析系统 - 前端 JavaScript

// DOM 元素
const uploadArea = document.getElementById('uploadArea');
const videoInput = document.getElementById('videoInput');
const selectFileBtn = document.getElementById('selectFileBtn');
const fileInfo = document.getElementById('fileInfo');
const fileName = document.getElementById('fileName');
const videoPreview = document.getElementById('videoPreview');
const changeFileBtn = document.getElementById('changeFileBtn');
const description = document.getElementById('description');
const analyzeBtn = document.getElementById('analyzeBtn');
const uploadSection = document.getElementById('uploadSection');
const resultsSection = document.getElementById('resultsSection');
const analysisContent = document.getElementById('analysisContent');
const disclaimerText = document.getElementById('disclaimerText');
const newAnalysisBtn = document.getElementById('newAnalysisBtn');
const printBtn = document.getElementById('printBtn');
const consultDoctorBtn = document.getElementById('consultDoctorBtn');
const errorMessage = document.getElementById('errorMessage');
const errorText = document.getElementById('errorText');
const closeErrorBtn = document.getElementById('closeErrorBtn');

// 当前选中的文件
let selectedFile = null;

// API 基础 URL
const API_BASE = window.location.origin;

// 初始化
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
    checkAPIHealth();
});

// 设置事件监听器
function setupEventListeners() {
    // 文件选择按钮
    selectFileBtn.addEventListener('click', () => {
        videoInput.click();
    });

    // 文件输入变化
    videoInput.addEventListener('change', (e) => {
        handleFileSelect(e.target.files[0]);
    });

    // 上传区域点击
    uploadArea.addEventListener('click', () => {
        videoInput.click();
    });

    // 拖拽上传
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('drag-over');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('drag-over');
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('drag-over');
        const file = e.dataTransfer.files[0];
        if (file && file.type.startsWith('video/')) {
            handleFileSelect(file);
        } else {
            showError('请上传视频文件');
        }
    });

    // 更换文件按钮
    changeFileBtn.addEventListener('click', () => {
        resetFileSelection();
    });

    // 分析按钮
    analyzeBtn.addEventListener('click', () => {
        analyzeVideo();
    });

    // 新分析按钮
    newAnalysisBtn.addEventListener('click', () => {
        resetToUpload();
    });

    // 打印按钮
    printBtn.addEventListener('click', () => {
        window.print();
    });

    // 咨询医生按钮
    consultDoctorBtn.addEventListener('click', () => {
        alert('请联系您的家庭医生或前往最近的医疗机构进行专业咨询。\n\n紧急情况请拨打急救电话。');
    });

    // 关闭错误按钮
    closeErrorBtn.addEventListener('click', () => {
        errorMessage.style.display = 'none';
    });
}

// 检查 API 健康状态
async function checkAPIHealth() {
    try {
        const response = await fetch(`${API_BASE}/api/health`);
        const data = await response.json();

        if (!data.ai_available) {
            showError('AI 服务未配置，请联系管理员配置 API 密钥');
        }
    } catch (error) {
        console.error('健康检查失败:', error);
        showError('无法连接到服务器，请检查服务是否运行');
    }
}

// 处理文件选择
function handleFileSelect(file) {
    if (!file) return;

    // 检查文件类型
    if (!file.type.startsWith('video/')) {
        showError('请选择视频文件');
        return;
    }

    // 检查文件大小（100MB）
    const maxSize = 100 * 1024 * 1024;
    if (file.size > maxSize) {
        showError('文件太大，最大支持 100MB');
        return;
    }

    selectedFile = file;

    // 显示文件信息
    fileName.textContent = file.name;

    // 显示视频预览
    const videoURL = URL.createObjectURL(file);
    videoPreview.src = videoURL;

    // 切换界面
    uploadArea.style.display = 'none';
    fileInfo.style.display = 'block';
    analyzeBtn.disabled = false;

    // 隐藏错误消息
    errorMessage.style.display = 'none';
}

// 重置文件选择
function resetFileSelection() {
    selectedFile = null;
    videoInput.value = '';
    videoPreview.src = '';
    uploadArea.style.display = 'block';
    fileInfo.style.display = 'none';
    analyzeBtn.disabled = true;
}

// 重置到上传界面
function resetToUpload() {
    resetFileSelection();
    description.value = '';
    uploadSection.style.display = 'block';
    resultsSection.style.display = 'none';
    errorMessage.style.display = 'none';
}

// 分析视频
async function analyzeVideo() {
    if (!selectedFile) {
        showError('请先选择视频文件');
        return;
    }

    // 显示加载状态
    setLoadingState(true);

    try {
        // 创建 FormData
        const formData = new FormData();
        formData.append('video', selectedFile);
        formData.append('description', description.value.trim());

        // 发送请求
        const response = await fetch(`${API_BASE}/api/analyze`, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (data.success) {
            // 显示结果
            displayResults(data);
        } else {
            showError(data.error || '分析失败，请重试');
        }
    } catch (error) {
        console.error('分析错误:', error);
        showError('网络错误或服务器无响应，请检查连接后重试');
    } finally {
        setLoadingState(false);
    }
}

// 设置加载状态
function setLoadingState(loading) {
    const btnText = analyzeBtn.querySelector('.btn-text');
    const btnLoading = analyzeBtn.querySelector('.btn-loading');

    if (loading) {
        btnText.style.display = 'none';
        btnLoading.style.display = 'flex';
        analyzeBtn.disabled = true;
    } else {
        btnText.style.display = 'block';
        btnLoading.style.display = 'none';
        analyzeBtn.disabled = false;
    }
}

// 显示分析结果
function displayResults(data) {
    // 设置免责声明
    disclaimerText.textContent = data.disclaimer;

    // 格式化分析内容
    const formattedAnalysis = formatAnalysis(data.analysis);
    analysisContent.innerHTML = formattedAnalysis;

    // 切换界面
    uploadSection.style.display = 'none';
    resultsSection.style.display = 'block';

    // 滚动到结果区域
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// 格式化分析结果
function formatAnalysis(text) {
    if (!text) return '<p>无分析结果</p>';

    // 将文本转换为 HTML
    let html = text;

    // 处理标题 (使用 ** 或 数字. 开头)
    html = html.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');

    // 处理段落
    html = html.replace(/\n\n+/g, '</p><p>');
    html = '<p>' + html + '</p>';

    // 处理列表
    html = html.replace(/<p>(\d+\.\s+.+?)<\/p>/g, (match, p1) => {
        const items = p1.split(/\n\d+\.\s+/);
        return '<ol><li>' + items.join('</li><li>') + '</li></ol>';
    });

    html = html.replace(/<p>-\s+(.+?)<\/p>/g, (match, p1) => {
        const items = p1.split(/\n-\s+/);
        return '<ul><li>' + items.join('</li><li>') + '</li></ul>';
    });

    // 添加章节标题样式
    html = html.replace(/<strong>(\d+\.[\s\S]+?[:：])<\/strong>/g, '<h3>$1</h3>');

    return html;
}

// 显示错误消息
function showError(message) {
    errorText.textContent = message;
    errorMessage.style.display = 'block';

    // 滚动到错误消息
    errorMessage.scrollIntoView({ behavior: 'smooth', block: 'center' });

    // 5秒后自动隐藏
    setTimeout(() => {
        errorMessage.style.display = 'none';
    }, 5000);
}

// 工具函数：格式化文件大小
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

// 工具函数：格式化时长
function formatDuration(seconds) {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}:${secs.toString().padStart(2, '0')}`;
}
