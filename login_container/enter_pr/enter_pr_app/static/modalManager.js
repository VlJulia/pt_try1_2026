// modalManager.js — универсальный модуль для создания сюжетных окон

(function() {
    // Создаёт новое модальное окно и возвращает его ID (или элемент)
    function createModal(title, htmlContent, onNextCallback) {
        // Уникальный ID для модалки
        const modalId = 'modal_' + Date.now() + '_' + Math.random().toString(36).substr(2, 6);
        
        // Создаём контейнер
        const modalDiv = document.createElement('div');
        modalDiv.id = modalId;
        modalDiv.className = 'modal';
        
        // Внутренняя структура
        modalDiv.innerHTML = `
            <div class="modal-content">
                <h3>${escapeHtml(title)}</h3>
                ${htmlContent}
                <button class="modal-next-btn">⟫ Вперёд ⟪</button>
            </div>
        `;
        
        document.body.appendChild(modalDiv);
        
        // Получаем кнопку
        const nextBtn = modalDiv.querySelector('.modal-next-btn');
        if (onNextCallback) {
            nextBtn.addEventListener('click', () => {
                modalDiv.style.display = 'none';
                modalDiv.remove(); // удаляем после закрытия
                onNextCallback();
            });
        } else {
            // Если колбэка нет, просто закрываем
            nextBtn.addEventListener('click', () => {
                modalDiv.style.display = 'none';
                modalDiv.remove();
            });
        }
        
        return modalDiv;
    }
    
    // Простая защита от XSS
    function escapeHtml(str) {
        return str.replace(/[&<>]/g, function(m) {
            if (m === '&') return '&amp;';
            if (m === '<') return '&lt;';
            if (m === '>') return '&gt;';
            return m;
        });
    }
    
    // Публичный API
    window.showModal = function(title, htmlContent, onNextCallback) {
        const modal = createModal(title, htmlContent, onNextCallback);
        modal.style.display = 'flex';
        return modal;
    };
})();