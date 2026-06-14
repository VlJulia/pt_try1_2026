(function () {
    // Вспомогательные функции
    function createElement(tag, classes = [], attrs = {}) {
        const el = document.createElement(tag);
        if (classes.length) el.classList.add(...classes);
        Object.entries(attrs).forEach(([key, value]) => {
            if (key === 'text') el.textContent = value;
            else if (key === 'html') el.innerHTML = value; // не используется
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

    // Элементы управления
    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', () => {
            localStorage.removeItem('currentUser');
            window.location.href = '/';
        });
    }

    const EMPLOYEES = [
        { id: 1, name: 'Михаил Петров', position: 'Генеральный директор', role: 'boss', status: 'online', avatar: 'МП' },
        { id: 2, name: 'Анна Смирнова', position: 'Менеджер проектов', role: 'colleague', status: 'online', avatar: 'АС' },
        { id: 3, name: 'Дмитрий Иванов', position: 'Разработчик', role: 'colleague', status: 'online', avatar: 'ДИ' },
        { id: 4, name: 'Елена Козлова', position: 'Дизайнер', role: 'colleague', status: 'offline', avatar: 'ЕК' },
        { id: 5, name: 'Сергей Волков', position: 'Аналитик', role: 'colleague', status: 'online', avatar: 'СВ' }
    ];
    const INITIAL_CHATS = {
        1: [
            { id: '1', senderId: 1, text: 'Добрый день! Нужно завтра предоставить отчет по проекту.', timestamp: new Date(Date.now() - 7200000).toISOString() },
            { id: '2', senderId: 'me', text: 'Здравствуйте! Конечно, подготовлю к завтрашнему утру.', timestamp: new Date(Date.now() - 7000000).toISOString() },
            { id: '3', senderId: 1, text: 'Отлично, жду. Спасибо!', timestamp: new Date(Date.now() - 6800000).toISOString() }
        ],
        2: [
            { id: '1', senderId: 2, text: 'Привет! Ты видел новые макеты?', timestamp: new Date(Date.now() - 3600000).toISOString() },
            { id: '2', senderId: 'me', text: 'Да, выглядят отлично!', timestamp: new Date(Date.now() - 3000000).toISOString() }
        ],
        3: [{ id: '1', senderId: 3, text: 'Можешь помочь с багом в API?', timestamp: new Date(Date.now() - 1800000).toISOString() }],
        4: [],
        5: [{ id: '1', senderId: 5, text: 'Нужна статистика по пользователям за последний месяц.', timestamp: new Date(Date.now() - 5400000).toISOString() }]
    };
    if (!localStorage.getItem('chatMessages')) {
        localStorage.setItem('chatMessages', JSON.stringify(INITIAL_CHATS));
    }

    let selectedEmployee = null;

    function renderEmployeeList() {
        const container = document.getElementById('employeeList');
        if (!container) return;
        container.innerHTML = '';
        const onlineCount = EMPLOYEES.filter(e => e.status === 'online').length;
        const onlineSpan = document.getElementById('onlineCount');
        if (onlineSpan) onlineSpan.textContent = onlineCount;

        EMPLOYEES.forEach(emp => {
            const messages = JSON.parse(localStorage.getItem('chatMessages'))[emp.id] || [];
            const lastMsg = messages.length ? messages[messages.length - 1].text.substring(0, 30) + (messages[messages.length - 1].text.length > 30 ? '...' : '') : 'Нет сообщений';
            const isSelected = selectedEmployee && selectedEmployee.id === emp.id;

            const button = createElement('button', ['employee-item']);
            if (isSelected) button.classList.add('selected');

            // avatar-container
            const avatarContainer = createElement('div', ['avatar-container']);
            const avatarDiv = createElement('div', ['avatar-large'], { text: emp.avatar });
            avatarContainer.appendChild(avatarDiv);
            if (emp.status === 'online') {
                avatarContainer.appendChild(createElement('div', ['online-indicator']));
            }
            button.appendChild(avatarContainer);

            // employee-info
            const infoDiv = createElement('div', ['employee-info']);
            const nameRow = createElement('div', ['flex', 'items-center', 'gap-2']);
            const nameP = createElement('p', ['employee-name'], { text: emp.name });
            nameRow.appendChild(nameP);
            if (emp.role === 'boss') {
                nameRow.appendChild(createCrownIcon());
            }
            infoDiv.appendChild(nameRow);

            const positionP = createElement('p', ['employee-position'], { text: emp.position });
            const lastMsgP = createElement('p', ['last-message'], { text: lastMsg });
            infoDiv.appendChild(positionP);
            infoDiv.appendChild(lastMsgP);
            button.appendChild(infoDiv);

            button.onclick = () => {
                selectedEmployee = emp;
                renderEmployeeList();
                renderChat();
            };
            container.appendChild(button);
        });
    }

    function renderChat() {
        const chatHeader = document.getElementById('chatHeader');
        const chatFooter = document.getElementById('chatFooter');
        const chatMessages = document.getElementById('chatMessages');
        if (!chatHeader || !chatFooter || !chatMessages) return;

        if (!selectedEmployee) {
            chatHeader.style.display = 'none';
            chatFooter.style.display = 'none';
            chatMessages.innerHTML = '';
            const placeholder = createElement('div', ['text-center', 'text-gray-500'], { text: 'Выберите сотрудника' });
            chatMessages.appendChild(placeholder);
            return;
        }

        chatHeader.style.display = 'flex';
        chatFooter.style.display = 'block';

        // Заполнение шапки
        const avatarLarge = document.querySelector('.chat-header .avatar-large');
        if (avatarLarge) avatarLarge.textContent = selectedEmployee.avatar;
        const chatName = document.getElementById('chatName');
        if (chatName) chatName.textContent = selectedEmployee.name;
        const crownIcon = document.getElementById('crownIcon');
        if (crownIcon) crownIcon.style.display = selectedEmployee.role === 'boss' ? 'inline-block' : 'none';
        const chatStatus = document.getElementById('chatStatus');
        if (chatStatus) {
            const statusSpan = createElement('span', [selectedEmployee.status === 'online' ? 'text-green-600' : 'text-gray-500'], { text: selectedEmployee.status === 'online' ? 'онлайн' : 'не в сети' });
            chatStatus.innerHTML = '';
            chatStatus.appendChild(document.createTextNode(`${selectedEmployee.position} • `));
            chatStatus.appendChild(statusSpan);
        }

        const messages = JSON.parse(localStorage.getItem('chatMessages'))[selectedEmployee.id] || [];
        chatMessages.innerHTML = '';
        if (messages.length === 0) {
            const emptyMsg = createElement('div', ['text-center', 'text-gray-500'], { text: `Начните общение с ${selectedEmployee.name}` });
            chatMessages.appendChild(emptyMsg);
        } else {
            messages.forEach(msg => {
                const isOwn = msg.senderId === 'me';
                const isBoss = !isOwn && selectedEmployee.role === 'boss';
                const wrapper = createElement('div', ['message-wrapper']);
                if (isOwn) wrapper.classList.add('own');

                const bubble = createElement('div', ['message-bubble']);
                const metaDiv = createElement('div', ['message-meta']);
                if (isOwn) metaDiv.classList.add('own');
                if (!isOwn) {
                    const nameSpan = createElement('span', [], { text: selectedEmployee.name });
                    metaDiv.appendChild(nameSpan);
                    if (isBoss) {
                        metaDiv.appendChild(createCrownIcon());
                    }
                }
                const timeSpan = createElement('span', [], { text: new Date(msg.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) });
                metaDiv.appendChild(timeSpan);
                bubble.appendChild(metaDiv);

                const textDiv = createElement('div', ['message-text'], { text: msg.text });
                if (isOwn) textDiv.classList.add('own');
                else if (isBoss) textDiv.classList.add('boss');
                else textDiv.classList.add('other');
                bubble.appendChild(textDiv);
                wrapper.appendChild(bubble);
                chatMessages.appendChild(wrapper);
            });
        }
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    const chatForm = document.getElementById('chatForm');
    if (chatForm) {
        chatForm.addEventListener('submit', function (e) {
            e.preventDefault();
            if (!selectedEmployee) return;
            const messageInput = document.getElementById('messageInput');
            if (!messageInput) return;
            const text = messageInput.value.trim();
            if (!text) return;
            const newMsg = {
                id: Date.now().toString(),
                senderId: 'me',
                text: text,
                timestamp: new Date().toISOString()
            };
            let chats = JSON.parse(localStorage.getItem('chatMessages'));
            if (!chats[selectedEmployee.id]) chats[selectedEmployee.id] = [];
            chats[selectedEmployee.id].push(newMsg);
            localStorage.setItem('chatMessages', JSON.stringify(chats));
            messageInput.value = '';
            renderChat();
            renderEmployeeList();
        });
    }

    if (EMPLOYEES.length) selectedEmployee = EMPLOYEES[0];
    renderEmployeeList();
    renderChat();
})();
/*
(function () {
    document.getElementById('logoutBtn').addEventListener('click', () => {
        localStorage.removeItem('currentUser');
        window.location.href = '/';
    });

    const EMPLOYEES = [
        { id: 1, name: 'Михаил Петров', position: 'Генеральный директор', role: 'boss', status: 'online', avatar: 'МП' },
        { id: 2, name: 'Анна Смирнова', position: 'Менеджер проектов', role: 'colleague', status: 'online', avatar: 'АС' },
        { id: 3, name: 'Дмитрий Иванов', position: 'Разработчик', role: 'colleague', status: 'online', avatar: 'ДИ' },
        { id: 4, name: 'Елена Козлова', position: 'Дизайнер', role: 'colleague', status: 'offline', avatar: 'ЕК' },
        { id: 5, name: 'Сергей Волков', position: 'Аналитик', role: 'colleague', status: 'online', avatar: 'СВ' }
    ];
    const INITIAL_CHATS = {
        1: [
            { id: '1', senderId: 1, text: 'Добрый день! Нужно завтра предоставить отчет по проекту.', timestamp: new Date(Date.now() - 7200000).toISOString() },
            { id: '2', senderId: 'me', text: 'Здравствуйте! Конечно, подготовлю к завтрашнему утру.', timestamp: new Date(Date.now() - 7000000).toISOString() },
            { id: '3', senderId: 1, text: 'Отлично, жду. Спасибо!', timestamp: new Date(Date.now() - 6800000).toISOString() }
        ],
        2: [
            { id: '1', senderId: 2, text: 'Привет! Ты видел новые макеты?', timestamp: new Date(Date.now() - 3600000).toISOString() },
            { id: '2', senderId: 'me', text: 'Да, выглядят отлично!', timestamp: new Date(Date.now() - 3000000).toISOString() }
        ],
        3: [{ id: '1', senderId: 3, text: 'Можешь помочь с багом в API?', timestamp: new Date(Date.now() - 1800000).toISOString() }],
        4: [],
        5: [{ id: '1', senderId: 5, text: 'Нужна статистика по пользователям за последний месяц.', timestamp: new Date(Date.now() - 5400000).toISOString() }]
    };
    if (!localStorage.getItem('chatMessages')) {
        localStorage.setItem('chatMessages', JSON.stringify(INITIAL_CHATS));
    }

    let selectedEmployee = null;

    function renderEmployeeList() {
        const container = document.getElementById('employeeList');
        container.innerHTML = '';
        const onlineCount = EMPLOYEES.filter(e => e.status === 'online').length;
        document.getElementById('onlineCount').textContent = onlineCount;

        EMPLOYEES.forEach(emp => {
            const messages = JSON.parse(localStorage.getItem('chatMessages'))[emp.id] || [];
            const lastMsg = messages.length ? messages[messages.length - 1].text.substring(0, 30) + (messages[messages.length - 1].text.length > 30 ? '...' : '') : 'Нет сообщений';
            const isSelected = selectedEmployee && selectedEmployee.id === emp.id;
            const div = document.createElement('button');
            div.className = `employee-item ${isSelected ? 'selected' : ''}`;
            div.innerHTML = `
                        <div class="avatar-container">
                            <div class="avatar-large">${emp.avatar}</div>
                            ${emp.status === 'online' ? '<div class="online-indicator"></div>' : ''}
                        </div>
                        <div class="employee-info">
                            <div class="flex items-center gap-2">
                                <p class="employee-name">${emp.name}</p>
                                ${emp.role === 'boss' ? '<svg class="crown-icon" viewBox="0 0 20 20" fill="currentColor"><path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z"/></svg>' : ''}
                            </div>
                            <p class="employee-position">${emp.position}</p>
                            <p class="last-message">${lastMsg}</p>
                        </div>
                    `;
            div.onclick = () => {
                selectedEmployee = emp;
                renderEmployeeList();  // обновить выделение
                renderChat();          // отобразить диалог
            };
            container.appendChild(div);
        });
    }

    function renderChat() {
        if (!selectedEmployee) {
            // Скрыть окно чата, если нет выбранного сотрудника
            document.getElementById('chatHeader').style.display = 'none';
            document.getElementById('chatFooter').style.display = 'none';
            document.getElementById('chatMessages').innerHTML = '<div class="text-center text-gray-500">Выберите сотрудника</div>';
            return;
        }

        // Показать окно чата
        document.getElementById('chatHeader').style.display = 'flex';
        document.getElementById('chatFooter').style.display = 'block';

        // Заполнить шапку
        document.querySelector('.chat-header .avatar-large').textContent = selectedEmployee.avatar;
        document.getElementById('chatName').textContent = selectedEmployee.name;
        document.getElementById('crownIcon').style.display = selectedEmployee.role === 'boss' ? 'inline-block' : 'none';
        document.getElementById('chatStatus').innerHTML = `${selectedEmployee.position} • <span class="${selectedEmployee.status === 'online' ? 'text-green-600' : 'text-gray-500'}">${selectedEmployee.status === 'online' ? 'онлайн' : 'не в сети'}</span>`;

        // Получить сообщения
        const messages = JSON.parse(localStorage.getItem('chatMessages'))[selectedEmployee.id] || [];
        const container = document.getElementById('chatMessages');
        container.innerHTML = '';

        if (messages.length === 0) {
            container.innerHTML = '<div class="text-center text-gray-500">Начните общение с ' + selectedEmployee.name + '</div>';
        } else {
            messages.forEach(msg => {
                const isOwn = msg.senderId === 'me';
                const isBoss = !isOwn && selectedEmployee.role === 'boss';
                const wrapper = document.createElement('div');
                wrapper.className = `message-wrapper ${isOwn ? 'own' : ''}`;
                wrapper.innerHTML = `
                            <div class="message-bubble">
                                <div class="message-meta ${isOwn ? 'own' : ''}">
                                    ${!isOwn ? `<span>${selectedEmployee.name}</span>${isBoss ? '<svg class="crown-icon" viewBox="0 0 20 20" fill="currentColor"><path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z"/></svg>' : ''}` : ''}
                                    <span>${new Date(msg.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
                                </div>
                                <div class="message-text ${isOwn ? 'own' : (isBoss ? 'boss' : 'other')}">${msg.text}</div>
                            </div>
                        `;
                container.appendChild(wrapper);
            });
        }
        // Прокрутить вниз
        container.scrollTop = container.scrollHeight;
    }

    // Обработка отправки сообщения
    document.getElementById('chatForm').addEventListener('submit', function (e) {
        e.preventDefault();
        if (!selectedEmployee) return;
        const text = document.getElementById('messageInput').value.trim();
        if (!text) return;
        const newMsg = {
            id: Date.now().toString(),
            senderId: 'me',
            text: text,
            timestamp: new Date().toISOString()
        };
        let chats = JSON.parse(localStorage.getItem('chatMessages'));
        if (!chats[selectedEmployee.id]) chats[selectedEmployee.id] = [];
        chats[selectedEmployee.id].push(newMsg);
        localStorage.setItem('chatMessages', JSON.stringify(chats));
        document.getElementById('messageInput').value = '';
        renderChat();          // обновить диалог
        renderEmployeeList();   // обновить последнее сообщение в списке
    });

    // Инициализация: выбрать первого сотрудника и отобразить
    if (EMPLOYEES.length) selectedEmployee = EMPLOYEES[0];
    renderEmployeeList();
    renderChat();
})();
*/