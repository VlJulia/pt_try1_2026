function initializeAccountPage(config) {
    const startTimeStr = config.startTimeStr;
    const timeLimitMinutes = config.timeLimitMinutes;
    const csrfToken = config.csrfToken;
    const createTaskUrl = config.createTaskUrl;
    const deleteTaskUrl = config.deleteTaskUrl;
    const refreshTokenUrl = config.refreshTokenUrl;
    const redirectToTaskUrl = config.redirectToTaskUrl;

    function updateButtonStatus() {
        const cell = document.getElementById(config.actionCellId);
        const refreshCell = document.getElementById(config.refreshCellId);
        
        if (!cell) return;
        
        const taskId = cell.getAttribute('data-task-id');
        const taskUuid = cell.getAttribute('data-task-uuid');

        // --- ФУНКЦИИ УПРАВЛЕНИЯ КНОПКАМИ ---

        function setRefreshButton() {
            if (!refreshCell) return;
            refreshCell.innerHTML = `
                <form method="POST" action="${refreshTokenUrl}">
                    <input type="hidden" name="csrfmiddlewaretoken" value="${csrfToken}">
                    <input type="hidden" name="id_task" value="${taskId}">
                    <input type="hidden" name="task_token" value="${taskUuid}">
                    <button type="submit" class="refresh-btn">Обновить</button>
                </form>
            `;
        }

        function setFinishButton() {
            if (!refreshCell) return;
            refreshCell.innerHTML = `
                <form method="POST" action="${deleteTaskUrl}">
                    <input type="hidden" name="csrfmiddlewaretoken" value="${csrfToken}">
                    <input type="hidden" name="id_task" value="${taskId}">
                    <input type="hidden" name="task_token" value="${taskUuid}">
                    <button type="submit" class="refresh-btn">Закончить</button>
                </form>
            `;
        }

        function setStartButton() {
            cell.innerHTML = `
                <form method="POST" action="${createTaskUrl}">
                    <input type="hidden" name="csrfmiddlewaretoken" value="${csrfToken}">
                    <input type="hidden" name="task_token" value="${taskUuid}">
                    <button type="submit" class="start-submit">Начать задание</button>
                </form>
            `;
        }

        function setRedirectButton() {
            cell.innerHTML = `
                <form method="POST" action="${redirectToTaskUrl}">
                    <input type="hidden" name="csrfmiddlewaretoken" value="${csrfToken}">
                    <input type="hidden" name="id_task" value="${taskId}">
                    <input type="hidden" name="task_token" value="${taskUuid}">
                    <button type="submit">Перейти к заданию</button>
                </form>
            `;
        }

        // --- ЛОГИКА ПЕРЕКЛЮЧЕНИЯ СОСТОЯНИЙ ---
        
        if (!startTimeStr) {
            setRefreshButton();
            setStartButton();
            return;
        }
        
        const startTime = new Date(startTimeStr);
        const now = new Date();
        const timeDiffMinutes = (now - startTime) / 1000 / 60;

        if (timeDiffMinutes <= timeLimitMinutes) {
            setFinishButton();
            setRedirectButton();
        } else {
            setRefreshButton();
            setStartButton();
        }
    }
    
    setInterval(updateButtonStatus, 1000);
    updateButtonStatus();
}

