(function () {
    function createElement(tag, classes = [], attrs = {}) {
        const el = document.createElement(tag);
        if (classes.length) el.classList.add(...classes);
        Object.entries(attrs).forEach(([key, value]) => {
            if (key === 'text') el.textContent = value;
            else el.setAttribute(key, value);
        });
        return el;
    }

    function getPriorityClass(p) {
        return p === 'high' ? 'badge-high' : p === 'medium' ? 'badge-medium' : 'badge-low';
    }

    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', () => {
            localStorage.removeItem('currentUser');
            window.location.href = '/';
        });
    }

    if (!localStorage.getItem('tasks')) {
        const initialTasks = [
            { id: '1', title: 'Review Q4 financial report', completed: false, priority: 'high', dueDate: '2026-03-08' },
            { id: '2', title: 'Update project documentation', completed: false, priority: 'medium', dueDate: '2026-03-10' },
            { id: '3', title: 'Schedule team meeting', completed: true, priority: 'low', dueDate: '2026-03-06' },
            { id: '4', title: 'Prepare presentation slides', completed: false, priority: 'high', dueDate: '2026-03-07' }
        ];
        localStorage.setItem('tasks', JSON.stringify(initialTasks));
    }

    function renderTasks() {
        const tasks = JSON.parse(localStorage.getItem('tasks')) || [];
        const active = tasks.filter(t => !t.completed);
        const completed = tasks.filter(t => t.completed);

        const activeCountSpan = document.getElementById('activeCount');
        const completedCountSpan = document.getElementById('completedCount');
        if (activeCountSpan) activeCountSpan.textContent = active.length;
        if (completedCountSpan) completedCountSpan.textContent = completed.length;

        const activeContainer = document.getElementById('activeTasksContainer');
        const completedContainer = document.getElementById('completedTasksContainer');
        if (!activeContainer || !completedContainer) return;
        activeContainer.innerHTML = '';
        completedContainer.innerHTML = '';

        function createTaskItem(task, isCompleted) {
            const div = createElement('div', ['flex', 'items-start', 'gap-3', 'p-3', 'border', 'rounded-lg']);
            if (isCompleted) div.classList.add('bg-gray-50');
            else div.classList.add('hover:bg-gray-50');

            const chk = createElement('input', ['task-checkbox'], { type: 'checkbox' });
            chk.dataset.id = task.id;
            if (task.completed) chk.checked = true;
            chk.addEventListener('change', () => {
                let tasks = JSON.parse(localStorage.getItem('tasks')) || [];
                tasks = tasks.map(t => t.id === task.id ? { ...t, completed: !t.completed } : t);
                localStorage.setItem('tasks', JSON.stringify(tasks));
                renderTasks();
            });
            div.appendChild(chk);

            const infoDiv = createElement('div', ['flex-1']);
            const titleP = createElement('p', ['text-sm'], { text: task.title });
            if (task.completed) titleP.classList.add('line-through', 'text-gray-500');
            infoDiv.appendChild(titleP);

            const detailsDiv = createElement('div', ['flex', 'items-center', 'gap-2', 'mt-1']);
            const prioritySpan = createElement('span', ['badge', getPriorityClass(task.priority)], { text: task.priority });
            const dueSpan = createElement('span', ['text-xs', 'text-gray-500'], { text: `Due: ${new Date(task.dueDate).toLocaleDateString()}` });
            detailsDiv.appendChild(prioritySpan);
            detailsDiv.appendChild(dueSpan);
            infoDiv.appendChild(detailsDiv);
            div.appendChild(infoDiv);

            const deleteBtn = createElement('button', ['btn-icon', 'text-red-600']);
            const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
            svg.setAttribute('width', '16');
            svg.setAttribute('height', '16');
            svg.setAttribute('viewBox', '0 0 24 24');
            svg.setAttribute('fill', 'none');
            svg.setAttribute('stroke', 'currentColor');
            svg.setAttribute('stroke-width', '2');
            const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
            path.setAttribute('d', 'M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16');
            svg.appendChild(path);
            deleteBtn.appendChild(svg);
            deleteBtn.dataset.id = task.id;
            deleteBtn.addEventListener('click', () => {
                let tasks = JSON.parse(localStorage.getItem('tasks')) || [];
                tasks = tasks.filter(t => t.id !== task.id);
                localStorage.setItem('tasks', JSON.stringify(tasks));
                renderTasks();
            });
            div.appendChild(deleteBtn);
            return div;
        }

        active.forEach(task => activeContainer.appendChild(createTaskItem(task, false)));
        completed.forEach(task => completedContainer.appendChild(createTaskItem(task, true)));
    }

    const addForm = document.getElementById('addTaskForm');
    if (addForm) {
        addForm.addEventListener('submit', function (e) {
            e.preventDefault();
            const titleInput = document.getElementById('newTaskTitle');
            if (!titleInput) return;
            const title = titleInput.value.trim();
            if (!title) return;
            const newTask = {
                id: Date.now().toString(),
                title: title,
                completed: false,
                priority: 'medium',
                dueDate: new Date(Date.now() + 86400000 * 3).toISOString().split('T')[0]
            };
            let tasks = JSON.parse(localStorage.getItem('tasks')) || [];
            tasks.push(newTask);
            localStorage.setItem('tasks', JSON.stringify(tasks));
            titleInput.value = '';
            renderTasks();
        });
    }

    renderTasks();
})();

/*
(function () {
    if (!localStorage.getItem('tasks')) {
        const initialTasks = [ /* как в dashboard //тут *];
        localStorage.setItem('tasks', JSON.stringify(initialTasks));
    }
    document.getElementById('logoutBtn').addEventListener('click', () => {
        localStorage.removeItem('currentUser');
        window.location.href = '/';
    });

    function getPriorityClass(p) {
        return p === 'high' ? 'badge-high' : p === 'medium' ? 'badge-medium' : 'badge-low';
    }
    function renderTasks() {
        const tasks = JSON.parse(localStorage.getItem('tasks')) || [];
        const active = tasks.filter(t => !t.completed);
        const completed = tasks.filter(t => t.completed);

        document.getElementById('activeCount').textContent = active.length;
        document.getElementById('completedCount').textContent = completed.length;

        const activeContainer = document.getElementById('activeTasksContainer');
        const completedContainer = document.getElementById('completedTasksContainer');
        activeContainer.innerHTML = '';
        completedContainer.innerHTML = '';

        active.forEach(task => {
            const div = document.createElement('div');
            div.className = 'flex items-start gap-3 p-3 border rounded-lg hover:bg-gray-50';
            div.innerHTML = `
                        <input type="checkbox" class="task-checkbox" data-id="${task.id}">
                        <div class="flex-1">
                            <p class="text-sm">${task.title}</p>
                            <div class="flex items-center gap-2 mt-1">
                                <span class="badge ${getPriorityClass(task.priority)}">${task.priority}</span>
                                <span class="text-xs text-gray-500">Due: ${new Date(task.dueDate).toLocaleDateString()}</span>
                            </div>
                        </div>
                        <button class="btn-icon text-red-600 delete-task" data-id="${task.id}">
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/></svg>
                        </button>
                    `;
            activeContainer.appendChild(div);
        });

        completed.forEach(task => {
            const div = document.createElement('div');
            div.className = 'flex items-start gap-3 p-3 border rounded-lg bg-gray-50';
            div.innerHTML = `
                        <input type="checkbox" class="task-checkbox" data-id="${task.id}" checked>
                        <div class="flex-1">
                            <p class="text-sm line-through text-gray-500">${task.title}</p>
                            <div class="flex items-center gap-2 mt-1">
                                <span class="badge ${getPriorityClass(task.priority)}">${task.priority}</span>
                                <span class="text-xs text-gray-500">Due: ${new Date(task.dueDate).toLocaleDateString()}</span>
                            </div>
                        </div>
                        <button class="btn-icon text-red-600 delete-task" data-id="${task.id}">
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/></svg>
                        </button>
                    `;
            completedContainer.appendChild(div);
        });

        document.querySelectorAll('.task-checkbox').forEach(cb => {
            cb.addEventListener('change', function () {
                const taskId = this.dataset.id;
                let tasks = JSON.parse(localStorage.getItem('tasks')) || [];
                tasks = tasks.map(t => t.id === taskId ? { ...t, completed: !t.completed } : t);
                localStorage.setItem('tasks', JSON.stringify(tasks));
                renderTasks();
            });
        });
        document.querySelectorAll('.delete-task').forEach(btn => {
            btn.addEventListener('click', function () {
                const taskId = this.dataset.id;
                let tasks = JSON.parse(localStorage.getItem('tasks')) || [];
                tasks = tasks.filter(t => t.id !== taskId);
                localStorage.setItem('tasks', JSON.stringify(tasks));
                renderTasks();
            });
        });
    }

    document.getElementById('addTaskForm').addEventListener('submit', function (e) {
        e.preventDefault();
        const title = document.getElementById('newTaskTitle').value.trim();
        if (!title) return;
        const newTask = {
            id: Date.now().toString(),
            title: title,
            description: '',
            assignedBy: 'You',
            assignedByRole: 'colleague',
            priority: 'medium',
            dueDate: new Date(Date.now() + 86400000 * 3).toISOString().split('T')[0],
            completed: false,
            assignedAt: new Date().toISOString()
        };
        let tasks = JSON.parse(localStorage.getItem('tasks')) || [];
        tasks.push(newTask);
        localStorage.setItem('tasks', JSON.stringify(tasks));
        document.getElementById('newTaskTitle').value = '';
        renderTasks();
    });

    renderTasks();
})();

*/