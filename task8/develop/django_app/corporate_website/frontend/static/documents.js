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

    function createSvgIcon(path, viewBox = '0 0 24 24', width = 20, height = 20, stroke = 'currentColor', fill = 'none') {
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

    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', () => {
            localStorage.removeItem('currentUser');
            localStorage.removeItem('documents');
            localStorage.removeItem('accessRequests');
            localStorage.removeItem('tasks');
            localStorage.removeItem('chatMessages');
            window.location.href = '/';
        });
    }
    function downloadDocument(documentId) {
        window.location.href = `/api/data_service/v1/download_document/${documentId}/`;
    }

    function loadDocumentsFromAPI() {
        fetch('/api/data_service/v1/get_documents/')
            .then(response => response.json())
            .then(data => {
                localStorage.setItem('documents', JSON.stringify(data));
                renderDocuments();
                renderCategories();
            })
            .catch(error => {
                console.error('Ошибка при загрузке документов:', error);
        });
    }
    if (!localStorage.getItem('accessRequests')) {
        const initialRequests = [
            { id: 1, documentId: 7, documentName: 'Бюджет на 2026.xlsx', documentType: 'XLSX', requestedFrom: 'Михаил Петров', requestedAt: new Date(Date.now() - 3600000 * 2).toISOString(), status: 'pending', type: 'outgoing', requesterId: 1, ownerId: 2 },
            { id: 2, documentId: 8, documentName: 'Договор с поставщиком.pdf', documentType: 'PDF', requestedFrom: 'Анна Смирнова', requestedAt: new Date(Date.now() - 86400000).toISOString(), status: 'granted', type: 'outgoing', requesterId: 1, ownerId: 2 },
            { id: 3, documentId: 4, documentName: 'Маркетинговая стратегия.pptx', documentType: 'PPTX', requestedFrom: 'Сергей Волков', requestedAt: new Date(Date.now() - 86400000 * 2).toISOString(), status: 'granted', type: 'outgoing', requesterId: 1, ownerId: 2 },
            { id: 4, documentId: 3, documentName: 'Протокол совещания.pdf', documentType: 'PDF', requestedFrom: 'Дмитрий Иванов', requestedAt: new Date(Date.now() - 3600000 * 5).toISOString(), status: 'pending', type: 'incoming', requesterId: 3, ownerId: 1 },
            { id: 5, documentId: 6, documentName: 'Технические спецификации.docx', documentType: 'DOCX', requestedFrom: 'Елена Козлова', requestedAt: new Date(Date.now() - 3600000 * 8).toISOString(), status: 'pending', type: 'incoming', requesterId: 4, ownerId: 1 }
        ];
        localStorage.setItem('accessRequests', JSON.stringify(initialRequests));
    }

    let currentTab = 'documents';
    let searchQuery = '';
    let selectedCategory = 'Все';

    function getTypeClass(type) {
        if (type === 'PDF') return 'badge-pdf';
        if (type === 'DOCX') return 'badge-doc';
        if (type === 'XLSX') return 'badge-xlsx';
        return 'badge-doc';
    }

    function renderDocuments() {
        const docs = JSON.parse(localStorage.getItem('documents')) || [];
        const filtered = docs.filter(doc => {
            const matchSearch = doc.name.toLowerCase().includes(searchQuery.toLowerCase());
            const matchCategory = selectedCategory === 'Все' || doc.category === selectedCategory;
            return matchSearch && matchCategory;
        });
        const countSpan = document.getElementById('documentsCount');
        if (countSpan) countSpan.textContent = filtered.length;
        const container = document.getElementById('documentsList');
        if (!container) return;
        container.innerHTML = '';
        if (filtered.length === 0) {
            const emptyMsg = createElement('p', ['text-center', 'text-gray-500', 'py-8'], { text: 'Документы не найдены' });
            container.appendChild(emptyMsg);
            return;
        }
        filtered.forEach(doc => {
            const docDiv = createElement('div', ['document-item']);
            const iconDiv = createElement('div', ['document-icon']);
            const fileIcon = createSvgIcon('M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z');
            iconDiv.appendChild(fileIcon);
            docDiv.appendChild(iconDiv);

            const infoDiv = createElement('div', ['document-info']);
            const nameP = createElement('p', ['document-name'], { text: doc.name });
            infoDiv.appendChild(nameP);
            const metaDiv = createElement('div', ['document-meta']);
            const typeSpan = createElement('span', ['badge', getTypeClass(doc.type)], { text: doc.type });
            const sizeSpan = createElement('span', [], { text: doc.size });
            const uploaderSpan = createElement('span', [], { text: doc.uploadedBy });
            const dateSpan = createElement('span', [], { text: new Date(doc.uploadedAt).toLocaleDateString() });
            metaDiv.appendChild(typeSpan);
            metaDiv.appendChild(sizeSpan);
            metaDiv.appendChild(createElement('span', [], { text: '•' }));
            metaDiv.appendChild(uploaderSpan);
            metaDiv.appendChild(createElement('span', [], { text: '•' }));
            metaDiv.appendChild(dateSpan);
            infoDiv.appendChild(metaDiv);
            docDiv.appendChild(infoDiv);

            const downloadBtn = createElement('button', ['btn-icon', 'download-doc']);
            downloadBtn.dataset.id = doc.id;
            const downloadIcon = createSvgIcon('M4 16v2a2 2 0 002 2h12a2 2 0 002-2v-2M16 8l-4-4-4 4m4-4v12', '0 0 24 24', 16, 16);
            downloadBtn.appendChild(downloadIcon);
            downloadBtn.addEventListener('click', () => downloadDocument(doc.id));
            docDiv.appendChild(downloadBtn);
            container.appendChild(docDiv);
        });
    }

    function renderCategories() {
        const docs = JSON.parse(localStorage.getItem('documents')) || [];
        const categories = ['Все', ...new Set(docs.map(d => d.category))];
        const container = document.getElementById('categoryFilter');
        if (!container) return;
        container.innerHTML = '';
        categories.forEach(cat => {
            const btn = createElement('button', ['btn-outline'], { text: cat });
            if (selectedCategory === cat) btn.classList.add('bg-gray-200');
            btn.onclick = () => {
                selectedCategory = cat;
                renderCategories();
                renderDocuments();
            };
            container.appendChild(btn);
        });
    }

    function renderAccessRequests() {
        const requests = JSON.parse(localStorage.getItem('accessRequests')) || [];
        const outgoing = requests.filter(r => r.type === 'outgoing' && r.requesterId === 1);
        const incoming = requests.filter(r => r.type === 'incoming' && r.ownerId === 1);
        const outgoingCountSpan = document.getElementById('outgoingCount');
        const incomingCountSpan = document.getElementById('incomingCount');
        const pendingSpan = document.getElementById('pendingCount');
        if (outgoingCountSpan) outgoingCountSpan.textContent = outgoing.length;
        if (incomingCountSpan) incomingCountSpan.textContent = incoming.filter(r => r.status === 'pending').length;
        if (pendingSpan) pendingSpan.textContent = incoming.filter(r => r.status === 'pending').length;

        const outgoingContainer = document.getElementById('outgoingRequests');
        const incomingContainer = document.getElementById('incomingRequests');
        if (outgoingContainer) outgoingContainer.innerHTML = '';
        if (incomingContainer) incomingContainer.innerHTML = '';

        outgoing.forEach(req => {
            const reqDiv = createElement('div', ['request-item']);
            const iconDiv = createElement('div', ['document-icon']);
            iconDiv.appendChild(createSvgIcon('M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z'));
            reqDiv.appendChild(iconDiv);
            const infoDiv = createElement('div', ['document-info']);
            const textP = createElement('p', ['text-sm']);
            textP.appendChild(document.createTextNode('Вы запросили доступ к файлу '));
            const fileNameSpan = createElement('span', ['font-medium'], { text: req.documentName });
            textP.appendChild(fileNameSpan);
            infoDiv.appendChild(textP);
            const metaDiv = createElement('div', ['document-meta']);
            const typeSpan = createElement('span', ['badge', getTypeClass(req.documentType)], { text: req.documentType });
            const fromSpan = createElement('span', [], { text: `От: ${req.requestedFrom}` });
            const dateSpan = createElement('span', [], { text: new Date(req.requestedAt).toLocaleString() });
            metaDiv.appendChild(typeSpan);
            metaDiv.appendChild(fromSpan);
            metaDiv.appendChild(dateSpan);
            infoDiv.appendChild(metaDiv);
            reqDiv.appendChild(infoDiv);
            const statusDiv = createElement('div', ['request-status', `status-${req.status}`], { text: req.status === 'pending' ? 'Ожидание' : (req.status === 'granted' ? 'Предоставлен' : 'Отклонён') });
            reqDiv.appendChild(statusDiv);
            if (req.status === 'granted') {
                const downloadBtn = createElement('button', ['btn-icon', 'download-doc']);
                downloadBtn.appendChild(createSvgIcon('M4 16v2a2 2 0 002 2h12a2 2 0 002-2v-2M16 8l-4-4-4 4m4-4v12', '0 0 24 24', 16, 16));
                downloadBtn.addEventListener('click', () => alert('Скачивание документа (демо)'));
                reqDiv.appendChild(downloadBtn);
            }
            if (outgoingContainer) outgoingContainer.appendChild(reqDiv);
        });

        incoming.forEach(req => {
            const reqDiv = createElement('div', ['request-item']);
            const iconDiv = createElement('div', ['document-icon']);
            iconDiv.appendChild(createSvgIcon('M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z'));
            reqDiv.appendChild(iconDiv);
            const infoDiv = createElement('div', ['document-info']);
            const textP = createElement('p', ['text-sm']);
            const requesterSpan = createElement('span', ['font-medium'], { text: req.requestedFrom });
            textP.appendChild(requesterSpan);
            textP.appendChild(document.createTextNode(' запросил доступ к файлу '));
            const fileNameSpan = createElement('span', ['font-medium'], { text: req.documentName });
            textP.appendChild(fileNameSpan);
            infoDiv.appendChild(textP);
            const metaDiv = createElement('div', ['document-meta']);
            const typeSpan = createElement('span', ['badge', getTypeClass(req.documentType)], { text: req.documentType });
            const dateSpan = createElement('span', [], { text: new Date(req.requestedAt).toLocaleString() });
            metaDiv.appendChild(typeSpan);
            metaDiv.appendChild(dateSpan);
            infoDiv.appendChild(metaDiv);
            reqDiv.appendChild(infoDiv);
            if (req.status === 'pending') {
                const btnGroup = createElement('div', ['flex', 'gap-2']);
                const approveBtn = createElement('button', ['btn-primary'], { text: 'Разрешить' });
                approveBtn.dataset.id = req.id;
                approveBtn.addEventListener('click', () => {
                    let requests = JSON.parse(localStorage.getItem('accessRequests')) || [];
                    requests = requests.map(r => r.id === req.id ? { ...r, status: 'granted' } : r);
                    localStorage.setItem('accessRequests', JSON.stringify(requests));
                    renderAccessRequests();
                });
                const denyBtn = createElement('button', ['btn-outline'], { text: 'Отклонить' });
                denyBtn.dataset.id = req.id;
                denyBtn.addEventListener('click', () => {
                    let requests = JSON.parse(localStorage.getItem('accessRequests')) || [];
                    requests = requests.map(r => r.id === req.id ? { ...r, status: 'denied' } : r);
                    localStorage.setItem('accessRequests', JSON.stringify(requests));
                    renderAccessRequests();
                });
                btnGroup.appendChild(approveBtn);
                btnGroup.appendChild(denyBtn);
                reqDiv.appendChild(btnGroup);
            } else {
                const statusDiv = createElement('div', ['request-status', `status-${req.status}`], { text: req.status === 'granted' ? 'Предоставлен' : 'Отклонён' });
                reqDiv.appendChild(statusDiv);
            }
            if (incomingContainer) incomingContainer.appendChild(reqDiv);
        });
    }

    const searchInput = document.getElementById('searchDocs');
    if (searchInput) {
        searchInput.addEventListener('input', (e) => {
            searchQuery = e.target.value;
            renderDocuments();
        });
    }
    const uploadBtn = document.getElementById('uploadBtn');
    if (uploadBtn) {
        uploadBtn.addEventListener('click', () => alert('Загрузка документа (демо)'));
    }

    const tabDocs = document.getElementById('tabDocuments');
    const tabAccess = document.getElementById('tabAccess');
    const documentsView = document.getElementById('documentsView');
    const accessView = document.getElementById('accessView');
    if (tabDocs && tabAccess && documentsView && accessView) {
        tabDocs.addEventListener('click', () => {
            currentTab = 'documents';
            tabDocs.classList.add('active');
            tabAccess.classList.remove('active');
            documentsView.style.display = 'block';
            accessView.style.display = 'none';
            renderDocuments();
            renderCategories();
        });
        tabAccess.addEventListener('click', () => {
            currentTab = 'access';
            tabAccess.classList.add('active');
            tabDocs.classList.remove('active');
            documentsView.style.display = 'none';
            accessView.style.display = 'block';
            renderAccessRequests();
        });
    }
    if (localStorage.getItem('documents')) {
        renderDocuments();
        renderCategories();
    } else {
        loadDocumentsFromAPI();
    }
    renderAccessRequests();
})();
