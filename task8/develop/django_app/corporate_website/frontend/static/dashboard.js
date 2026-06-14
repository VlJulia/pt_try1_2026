(function () {
    // Вспомогательные функции
    function createElement(tag, classes = [], attrs = {}) {
        const el = document.createElement(tag);
        if (classes.length) el.classList.add(...classes);
        Object.entries(attrs).forEach(([key, value]) => {
            if (key === 'text') el.textContent = value;
            else el.setAttribute(key, value);
        });
        return el;
    }

    function createSvgIcon(path, viewBox = '0 0 24 24', width = 16, height = 16, stroke = 'currentColor', fill = 'none') {
        const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
        svg.setAttribute('width', width);
        svg.setAttribute('height', height);
        svg.setAttribute('viewBox', viewBox);
        svg.setAttribute('fill', fill);
        svg.setAttribute('stroke', stroke);
        svg.setAttribute('stroke-width', '2');
        const pathEl = document.createElementNS('http://www.w3.org/2000/svg', 'path');
        pathEl.setAttribute('d', path);
        svg.appendChild(pathEl);
        return svg;
    }

    function createCrownIcon() {
        const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
        svg.setAttribute('viewBox', '0 0 20 20');
        svg.setAttribute('fill', 'currentColor');
        svg.classList.add('crown-icon');
        const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
        path.setAttribute('d', 'M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z');
        svg.appendChild(path);
        return svg;
    }

    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', () => {
            localStorage.removeItem('currentUser');
            window.location.href = '/';
        });
    }

    // Инициализация данных
    if (!localStorage.getItem('tasks')) {
        const initialTasks = [
            { id: '1', title: 'Подготовить отчет по проекту', description: 'Нужен детальный отчет по текущему статусу проекта с финансовыми показателями', assignedBy: 'Михаил Петров', assignedByRole: 'boss', priority: 'high', dueDate: '2026-03-07', completed: false, assignedAt: new Date(Date.now() - 86400000 * 2).toISOString() },
            { id: '2', title: 'Проверить макеты дизайна', description: 'Просмотреть новые макеты и дать обратную связь', assignedBy: 'Анна Смирнова', assignedByRole: 'colleague', priority: 'medium', dueDate: '2026-03-10', completed: false, assignedAt: new Date(Date.now() - 86400000).toISOString() },
            { id: '3', title: 'Исправить баг в API', description: 'Критическая ошибка в эндпоинте /api/users', assignedBy: 'Дмитрий Иванов', assignedByRole: 'colleague', priority: 'high', dueDate: '2026-03-08', completed: false, assignedAt: new Date(Date.now() - 3600000 * 5).toISOString() },
            { id: '4', title: 'Обновить документацию', description: 'Добавить описание новых функций в техническую документацию', assignedBy: 'Анна Смирнова', assignedByRole: 'colleague', priority: 'low', dueDate: '2026-03-12', completed: false, assignedAt: new Date(Date.now() - 86400000 * 3).toISOString() },
            { id: '5', title: 'Провести code review', description: 'Проверить pull request от команды разработки', assignedBy: 'Михаил Петров', assignedByRole: 'boss', priority: 'medium', dueDate: '2026-03-09', completed: false, assignedAt: new Date(Date.now() - 86400000).toISOString() },
            { id: '6', title: 'Подготовить презентацию для клиента', description: 'Презентация должна включать демо и roadmap', assignedBy: 'Михаил Петров', assignedByRole: 'boss', priority: 'high', dueDate: '2026-03-05', completed: true, assignedAt: new Date(Date.now() - 86400000 * 5).toISOString() },
            { id: '7', title: 'Анализ конкурентов', description: 'Исследование рынка и основных конкурентов', assignedBy: 'Сергей Волков', assignedByRole: 'colleague', priority: 'medium', dueDate: '2026-03-03', completed: true, assignedAt: new Date(Date.now() - 86400000 * 7).toISOString() },
            { id: '8', title: 'Настроить CI/CD pipeline', description: 'Автоматизация процесса деплоя', assignedBy: 'Дмитрий Иванов', assignedByRole: 'colleague', priority: 'low', dueDate: '2026-03-01', completed: true, assignedAt: new Date(Date.now() - 86400000 * 10).toISOString() }
        ];
        localStorage.setItem('tasks', JSON.stringify(initialTasks));
    }

    function getPriorityClass(p) {
        if (p === 'high') return 'badge-high';
        if (p === 'medium') return 'badge-medium';
        return 'badge-low';
    }
    function getPriorityText(p) {
        return p === 'high' ? 'Высокий' : p === 'medium' ? 'Средний' : 'Низкий';
    }
    function formatDate(d) { return new Date(d).toLocaleDateString('ru-RU'); }

    function renderTasks(showCompleted) {
        const tasks = JSON.parse(localStorage.getItem('tasks')) || [];
        const filtered = tasks.filter(t => t.completed === showCompleted);
        const sorted = filtered.sort((a, b) => {
            if (a.assignedByRole === 'boss' && b.assignedByRole !== 'boss') return -1;
            if (a.assignedByRole !== 'boss' && b.assignedByRole === 'boss') return 1;
            const order = { high: 0, medium: 1, low: 2 };
            return order[a.priority] - order[b.priority];
        });

        const container = document.getElementById('tasksContainer');
        if (!container) return;
        container.innerHTML = '';
        if (sorted.length === 0) {
            const emptyMsg = createElement('p', ['text-center', 'text-gray-500', 'py-8'], { text: 'Нет задач' });
            container.appendChild(emptyMsg);
            return;
        }

        sorted.forEach(task => {
            const days = Math.ceil((new Date(task.dueDate) - Date.now()) / 86400000);
            const isOverdue = days < 0 && !task.completed;
            const isSoon = days <= 2 && days >= 0 && !task.completed;
            let dueText = formatDate(task.dueDate);
            if (isOverdue) dueText = `Просрочено на ${Math.abs(days)} дн.`;
            else if (isSoon) dueText = `Осталось ${days} дн.`;

            const card = createElement('div', ['task-card']);
            if (task.assignedByRole === 'boss') card.classList.add('boss');
            if (isOverdue) card.classList.add('overdue');

            // header
            const header = createElement('div', ['task-header']);
            const chk = createElement('input', ['task-checkbox'], { type: 'checkbox' });
            chk.dataset.id = task.id;
            if (task.completed) chk.checked = true;
            chk.addEventListener('change', function () {
                let tasks = JSON.parse(localStorage.getItem('tasks')) || [];
                tasks = tasks.map(t => t.id === task.id ? { ...t, completed: !t.completed } : t);
                localStorage.setItem('tasks', JSON.stringify(tasks));
                const activeTab = document.querySelector('#tabActive').classList.contains('active');
                renderTasks(!activeTab);
                updateCounts();
            });
            header.appendChild(chk);

            const contentDiv = createElement('div', ['task-content']);
            const title = createElement('h3', ['task-title'], { text: task.title });
            if (task.completed) title.classList.add('completed');
            const desc = createElement('p', ['task-description'], { text: task.description });
            contentDiv.appendChild(title);
            contentDiv.appendChild(desc);
            header.appendChild(contentDiv);

            const badge = createElement('span', ['badge', getPriorityClass(task.priority)], { text: getPriorityText(task.priority) });
            header.appendChild(badge);
            card.appendChild(header);

            // meta
            const meta = createElement('div', ['task-meta']);
            const assignedDiv = createElement('div', ['meta-item']);
            const userIcon = createSvgIcon('M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z');
            assignedDiv.appendChild(userIcon);
            assignedDiv.appendChild(createElement('span', [], { text: task.assignedBy }));
            if (task.assignedByRole === 'boss') {
                assignedDiv.appendChild(createCrownIcon());
            }
            meta.appendChild(assignedDiv);

            const dueDiv = createElement('div', ['meta-item']);
            if (isOverdue) dueDiv.classList.add('urgent');
            else if (isSoon) dueDiv.classList.add('warning');
            const clockIcon = createSvgIcon('M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z');
            dueDiv.appendChild(clockIcon);
            dueDiv.appendChild(createElement('span', [], { text: dueText }));
            meta.appendChild(dueDiv);
            card.appendChild(meta);

            container.appendChild(card);
        });
    }

    function updateCounts() {
        const tasks = JSON.parse(localStorage.getItem('tasks')) || [];
        const activeCountSpan = document.getElementById('activeCount');
        const completedCountSpan = document.getElementById('completedCount');
        if (activeCountSpan) activeCountSpan.textContent = tasks.filter(t => !t.completed).length;
        if (completedCountSpan) completedCountSpan.textContent = tasks.filter(t => t.completed).length;
    }

    const tabActive = document.getElementById('tabActive');
    const tabCompleted = document.getElementById('tabCompleted');
    if (tabActive && tabCompleted) {
        tabActive.addEventListener('click', () => {
            tabActive.classList.add('active');
            tabCompleted.classList.remove('active');
            renderTasks(false);
        });
        tabCompleted.addEventListener('click', () => {
            tabCompleted.classList.add('active');
            tabActive.classList.remove('active');
            renderTasks(true);
        });
    }

    renderTasks(false);
    updateCounts();
})();
/*
(function () {
    // Инициализация данных
    if (!localStorage.getItem('tasks')) {
        const initialTasks = [
            { id: '1', title: 'Подготовить отчет по проекту', description: 'Нужен детальный отчет по текущему статусу проекта с финансовыми показателями', assignedBy: 'Михаил Петров', assignedByRole: 'boss', priority: 'high', dueDate: '2026-03-07', completed: false, assignedAt: new Date(Date.now() - 86400000 * 2).toISOString() },
            { id: '2', title: 'Проверить макеты дизайна', description: 'Просмотреть новые макеты и дать обратную связь', assignedBy: 'Анна Смирнова', assignedByRole: 'colleague', priority: 'medium', dueDate: '2026-03-10', completed: false, assignedAt: new Date(Date.now() - 86400000).toISOString() },
            { id: '3', title: 'Исправить баг в API', description: 'Критическая ошибка в эндпоинте /api/users', assignedBy: 'Дмитрий Иванов', assignedByRole: 'colleague', priority: 'high', dueDate: '2026-03-08', completed: false, assignedAt: new Date(Date.now() - 3600000 * 5).toISOString() },
            { id: '4', title: 'Обновить документацию', description: 'Добавить описание новых функций в техническую документацию', assignedBy: 'Анна Смирнова', assignedByRole: 'colleague', priority: 'low', dueDate: '2026-03-12', completed: false, assignedAt: new Date(Date.now() - 86400000 * 3).toISOString() },
            { id: '5', title: 'Провести code review', description: 'Проверить pull request от команды разработки', assignedBy: 'Михаил Петров', assignedByRole: 'boss', priority: 'medium', dueDate: '2026-03-09', completed: false, assignedAt: new Date(Date.now() - 86400000).toISOString() },
            { id: '6', title: 'Подготовить презентацию для клиента', description: 'Презентация должна включать демо и roadmap', assignedBy: 'Михаил Петров', assignedByRole: 'boss', priority: 'high', dueDate: '2026-03-05', completed: true, assignedAt: new Date(Date.now() - 86400000 * 5).toISOString() },
            { id: '7', title: 'Анализ конкурентов', description: 'Исследование рынка и основных конкурентов', assignedBy: 'Сергей Волков', assignedByRole: 'colleague', priority: 'medium', dueDate: '2026-03-03', completed: true, assignedAt: new Date(Date.now() - 86400000 * 7).toISOString() },
            { id: '8', title: 'Настроить CI/CD pipeline', description: 'Автоматизация процесса деплоя', assignedBy: 'Дмитрий Иванов', assignedByRole: 'colleague', priority: 'low', dueDate: '2026-03-01', completed: true, assignedAt: new Date(Date.now() - 86400000 * 10).toISOString() }
        ];
        localStorage.setItem('tasks', JSON.stringify(initialTasks));
    }

    document.getElementById('logoutBtn').addEventListener('click', () => {
        localStorage.removeItem('currentUser');
        window.location.href = '/';
    });

    function getPriorityClass(p) {
        if (p === 'high') return 'badge-high';
        if (p === 'medium') return 'badge-medium';
        return 'badge-low';
    }
    function getPriorityText(p) {
        return p === 'high' ? 'Высокий' : p === 'medium' ? 'Средний' : 'Низкий';
    }
    function formatDate(d) { return new Date(d).toLocaleDateString('ru-RU'); }

    function renderTasks(showCompleted) {
        const tasks = JSON.parse(localStorage.getItem('tasks')) || [];
        const filtered = tasks.filter(t => t.completed === showCompleted);
        const sorted = filtered.sort((a, b) => {
            if (a.assignedByRole === 'boss' && b.assignedByRole !== 'boss') return -1;
            if (a.assignedByRole !== 'boss' && b.assignedByRole === 'boss') return 1;
            const order = { high: 0, medium: 1, low: 2 };
            return order[a.priority] - order[b.priority];
        });

        const container = document.getElementById('tasksContainer');
        container.innerHTML = '';
        if (sorted.length === 0) {
            container.innerHTML = '<p class="text-center text-gray-500 py-8">Нет задач</p>';
            return;
        }

        sorted.forEach(task => {
            const days = Math.ceil((new Date(task.dueDate) - Date.now()) / 86400000);
            const isOverdue = days < 0 && !task.completed;
            const isSoon = days <= 2 && days >= 0 && !task.completed;
            let dueText = formatDate(task.dueDate);
            if (isOverdue) dueText = `Просрочено на ${Math.abs(days)} дн.`;
            else if (isSoon) dueText = `Осталось ${days} дн.`;

            const div = document.createElement('div');
            div.className = `task-card ${task.assignedByRole === 'boss' ? 'boss' : ''} ${isOverdue ? 'overdue' : ''}`;
            div.innerHTML = `
                        <div class="task-header">
                            <input type="checkbox" class="task-checkbox" data-id="${task.id}" ${task.completed ? 'checked' : ''}>
                            <div class="task-content">
                                <h3 class="task-title ${task.completed ? 'completed' : ''}">${task.title}</h3>
                                <p class="task-description">${task.description}</p>
                            </div>
                            <span class="badge ${getPriorityClass(task.priority)}">${getPriorityText(task.priority)}</span>
                        </div>
                        <div class="task-meta">
                            <div class="meta-item">
                                <svg class="meta-icon" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"/></svg>
                                <span>${task.assignedBy}</span>
                                ${task.assignedByRole === 'boss' ? '<svg class="crown-icon" viewBox="0 0 20 20" fill="currentColor"><path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z"/></svg>' : ''}
                            </div>
                            <div class="meta-item ${isOverdue ? 'urgent' : (isSoon ? 'warning' : '')}">
                                <svg class="meta-icon" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"/></svg>
                                <span>${dueText}</span>
                            </div>
                        </div>
                    `;
            container.appendChild(div);
        });

        document.querySelectorAll('.task-checkbox').forEach(cb => {
            cb.addEventListener('change', function () {
                const taskId = this.dataset.id;
                let tasks = JSON.parse(localStorage.getItem('tasks')) || [];
                tasks = tasks.map(t => t.id === taskId ? { ...t, completed: !t.completed } : t);
                localStorage.setItem('tasks', JSON.stringify(tasks));
                const activeTab = document.querySelector('#tabActive').classList.contains('active');
                renderTasks(!activeTab);
                updateCounts();
            });
        });
    }

    function updateCounts() {
        const tasks = JSON.parse(localStorage.getItem('tasks')) || [];
        document.getElementById('activeCount').textContent = tasks.filter(t => !t.completed).length;
        document.getElementById('completedCount').textContent = tasks.filter(t => t.completed).length;
    }

    const tabActive = document.getElementById('tabActive');
    const tabCompleted = document.getElementById('tabCompleted');
    tabActive.addEventListener('click', () => {
        tabActive.classList.add('active');
        tabCompleted.classList.remove('active');
        renderTasks(false);
    });
    tabCompleted.addEventListener('click', () => {
        tabCompleted.classList.add('active');
        tabActive.classList.remove('active');
        renderTasks(true);
    });

    renderTasks(false);
    updateCounts();
})();
*/