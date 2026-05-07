let timer = null;
let timeLeft = 25 * 60;
let isRunning = false;
let isBreak = false;
let workMinutes = 25;
let breakMinutes = 5;
let data = { tasks: [], stats: { totalPomodoros: 0, totalMinutes: 0, daily: {} } };

const timerDisplay = document.getElementById('timer');
const statusDisplay = document.getElementById('status');
const startBtn = document.getElementById('startBtn');
const pauseBtn = document.getElementById('pauseBtn');
const resetBtn = document.getElementById('resetBtn');
const workTimeInput = document.getElementById('workTime');
const breakTimeInput = document.getElementById('breakTime');
const taskInput = document.getElementById('taskInput');
const addTaskBtn = document.getElementById('addTaskBtn');
const taskList = document.getElementById('taskList');
const logList = document.getElementById('logList');
const totalPomodorosEl = document.getElementById('totalPomodoros');
const totalMinutesEl = document.getElementById('totalMinutes');

async function loadData() {
  data = await window.getData();
  renderTasks();
  renderStats();
  renderLogs();
}

async function saveData() {
  await window.saveData(data);
}

function updateDisplay() {
  const mins = Math.floor(timeLeft / 60);
  const secs = timeLeft % 60;
  timerDisplay.textContent = `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  document.title = `${timerDisplay.textContent} - 番茄钟`;
}

function formatDate() {
  return new Date().toLocaleDateString('zh-CN');
}

function addLog(action) {
  const now = new Date();
  const time = now.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' });
  if (!data.stats.daily[formatDate()]) {
    data.stats.daily[formatDate()] = [];
  }
  data.stats.daily[formatDate()].unshift({ time, action });
  if (data.stats.daily[formatDate()].length > 50) {
    data.stats.daily[formatDate()].pop();
  }
}

function renderLogs() {
  const today = formatDate();
  const logs = data.stats.daily[today] || [];
  if (logs.length === 0) {
    logList.innerHTML = '<div class="log-empty">今日暂无记录</div>';
    return;
  }
  logList.innerHTML = logs.map(log => 
    `<div class="log-item"><span>${log.action}</span><span>${log.time}</span></div>`
  ).join('');
}

function startTimer() {
  if (isRunning) return;
  isRunning = true;
  startBtn.textContent = '运行中';
  startBtn.disabled = true;
  
  timer = setInterval(() => {
    timeLeft--;
    updateDisplay();
    
    if (timeLeft <= 0) {
      clearInterval(timer);
      timer = null;
      isRunning = false;
      
      if (isBreak) {
        isBreak = false;
        timeLeft = workMinutes * 60;
        statusDisplay.textContent = '专注时间';
        addLog('休息结束 🔄');
        window.showNotification({ title: '休息结束', body: '开始新的专注时间！' });
      } else {
        isBreak = true;
        timeLeft = breakMinutes * 60;
        statusDisplay.textContent = '休息时间';
        data.stats.totalPomodoros++;
        data.stats.totalMinutes += workMinutes;
        addLog(`完成 ${workMinutes} 分钟专注 ✅`);
        window.showNotification({ title: '番茄钟完成！', body: '恭喜！休息一下吧~' });
        saveData();
        renderStats();
        renderLogs();
      }
      
      startBtn.textContent = '开始';
      startBtn.disabled = false;
      updateDisplay();
    }
  }, 1000);
}

function pauseTimer() {
  if (!isRunning) return;
  clearInterval(timer);
  timer = null;
  isRunning = false;
  startBtn.textContent = '继续';
  startBtn.disabled = false;
}

function resetTimer() {
  pauseTimer();
  isBreak = false;
  timeLeft = (isBreak ? breakMinutes : workMinutes) * 60;
  statusDisplay.textContent = '准备开始';
  updateDisplay();
}

function renderTasks() {
  if (data.tasks.length === 0) {
    taskList.innerHTML = '<div class="log-empty">暂无任务</div>';
    return;
  }
  taskList.innerHTML = data.tasks.map((task, i) => 
    `<div class="task-item ${task.completed ? 'completed' : ''}">
      <input type="checkbox" class="task-checkbox" ${task.completed ? 'checked' : ''} data-index="${i}">
      <span class="task-text">${task.text}</span>
      <button class="task-delete" data-index="${i}">×</button>
    </div>`
  ).join('');
}

function renderStats() {
  totalPomodorosEl.textContent = data.stats.totalPomodoros;
  totalMinutesEl.textContent = data.stats.totalMinutes;
}

function addTask() {
  const text = taskInput.value.trim();
  if (!text) return;
  data.tasks.push({ text, completed: false, pomodoros: 0 });
  taskInput.value = '';
  saveData();
  renderTasks();
}

startBtn.addEventListener('click', startTimer);
pauseBtn.addEventListener('click', pauseTimer);
resetBtn.addEventListener('click', resetTimer);

workTimeInput.addEventListener('change', () => {
  workMinutes = Math.max(1, Math.min(60, parseInt(workTimeInput.value) || 25));
  workTimeInput.value = workMinutes;
  if (!isRunning && !isBreak) {
    timeLeft = workMinutes * 60;
    updateDisplay();
  }
});

breakTimeInput.addEventListener('change', () => {
  breakMinutes = Math.max(1, Math.min(30, parseInt(breakTimeInput.value) || 5));
  breakTimeInput.value = breakMinutes;
  if (!isRunning && isBreak) {
    timeLeft = breakMinutes * 60;
    updateDisplay();
  }
});

addTaskBtn.addEventListener('click', addTask);
taskInput.addEventListener('keypress', (e) => e.key === 'Enter' && addTask());

taskList.addEventListener('click', (e) => {
  if (e.target.classList.contains('task-delete')) {
    const i = parseInt(e.target.dataset.index);
    data.tasks.splice(i, 1);
    saveData();
    renderTasks();
  }
});

taskList.addEventListener('change', (e) => {
  if (e.target.classList.contains('task-checkbox')) {
    const i = parseInt(e.target.dataset.index);
    data.tasks[i].completed = e.target.checked;
    if (e.target.checked) {
      data.tasks[i].pomodoros++;
    }
    saveData();
    renderTasks();
  }
});

loadData();
updateDisplay();
