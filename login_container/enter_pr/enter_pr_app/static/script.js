(function() {
    const canvas = document.getElementById('gameCanvas');
    const ctx = canvas.getContext('2d');
    const tooltipDiv = document.getElementById('tooltip');

    let steps = 0;
    const MAX_STEPS = 10;
    let tableScale = 1.0;
    const SCALE_PER_STEP = 0.1;
    let shakeOffset = 0;
    let shakeIntensity = 0;
    let canStep = true;
    const stepCooldown = 250;
    let gameActive = true;
    let isFlashDriveFound = false;
    let flashDriveVisible = false;
    let allTrashCleaned = false;

    let gameStarted = false;

    // Параметры стола
    const FLOOR_Y = canvas.height - 50;
    const BASE_DESK_WIDTH = 400;
    const BASE_DESK_THICK = 18;
    const BASE_LEG_WIDTH = 16;
    const BASE_LEG_HEIGHT = 70;
    const BASE_PC_WIDTH = 45;
    const BASE_PC_HEIGHT = 80;

    // Предметы
    const cup = { type: 'cup', offsetX: 280, width: 22, height: 28, cleaned: false };
    const books = [
        { type: 'book', color: "#2e7d32", height: 10, cleaned: false, order: 0 },
        { type: 'book', color: "#8B4513", height: 10, cleaned: false, order: 1 },
        { type: 'book', color: "#2c3e50", height: 10, cleaned: false, order: 2 }
    ];
    const sticker = { type: 'sticker', cleaned: false };

    // Вспомогательные функции
    function getBooksRects(scale, deskLeft, deskTop) {
        const activeBooks = books.filter(b => !b.cleaned);
        const totalHeight = activeBooks.reduce((sum, b) => sum + b.height, 0) * scale;
        let currentY = deskTop - totalHeight + 2 * scale;
        const rects = [];
        for (let i = 0; i < activeBooks.length; i++) {
            const b = activeBooks[i];
            const h = b.height * scale;
            rects.push({
                x: deskLeft + 320 * scale,
                y: currentY,
                w: 48 * scale,
                h: h,
                book: b
            });
            currentY += h;
        }
        return rects;
    }

    function getStickerRect(scale, monitorX, monitorY, monitorW, monitorH) {
        const stickerW = 40 * scale;
        const stickerH = 40 * scale;
        const stickerX = monitorX + 5 * scale;
        const stickerY = monitorY + 5 * scale;
        return { x: stickerX, y: stickerY, w: stickerW, h: stickerH };
    }

    function getCupRect(scale, deskLeft, deskTop) {
        const x = deskLeft + cup.offsetX * scale;
        const y = deskTop - cup.height * scale + 3 * scale;
        const w = cup.width * scale;
        const h = cup.height * scale;
        return { x, y, w, h };
    }

    function getMonitorRect(scale, deskLeft, deskTop, deskWidth) {
        const monitorW = 150 * scale;
        const monitorH = 110 * scale;
        const monitorX = deskLeft + deskWidth/2 - monitorW/2;
        const monitorY = deskTop - monitorH - 1 * scale + (steps / MAX_STEPS) * 8;
        return { x: monitorX, y: monitorY, w: monitorW, h: monitorH };
    }

    function getPcRect(scale, deskLeft, deskWidth) {
        const rightLegX = deskLeft + deskWidth - 20 * scale - (BASE_LEG_WIDTH * scale);
        const pcWidth = BASE_PC_WIDTH * scale;
        const pcHeight = BASE_PC_HEIGHT * scale;
        const pcRightEdge = rightLegX;
        const pcLeftEdge = pcRightEdge - pcWidth;
        const pcY = FLOOR_Y - pcHeight;
        return { x: pcLeftEdge, y: pcY, w: pcWidth, h: pcHeight };
    }

    function getFlashDriveRect(scale, deskLeft, deskTop, deskWidth) {
        const rightLegX = deskLeft + deskWidth - 20 * scale - (BASE_LEG_WIDTH * scale);
        const pcWidth = BASE_PC_WIDTH * scale;
        const pcRightEdge = rightLegX;
        const flashW = 28 * scale;
        const flashH = 12 * scale;
        const flashX = pcRightEdge - flashW - 2 * scale;
        const flashY = deskTop - flashH;
        return { x: flashX, y: flashY, w: flashW, h: flashH };
    }

    function getScaledDeskParams(scale) {
        const deskLeft = canvas.width/2 - (BASE_DESK_WIDTH * scale)/2;
        const deskTop = FLOOR_Y - (BASE_LEG_HEIGHT * scale) - (BASE_DESK_THICK * scale);
        return { deskLeft, deskTop };
    }

    // Подсказка при наведении
    function onMouseMove(e) {
        if (!gameStarted || steps < MAX_STEPS) {
            tooltipDiv.style.display = 'none';
            return;
        }
        const rect = canvas.getBoundingClientRect();
        const scaleX = canvas.width / rect.width;
        const scaleY = canvas.height / rect.height;
        let mouseX = (e.clientX - rect.left) * scaleX;
        let mouseY = (e.clientY - rect.top) * scaleY;

        const { deskLeft, deskTop } = getScaledDeskParams(tableScale);
        const deskWidth = BASE_DESK_WIDTH * tableScale;

        let tooltipText = null;
        // Стикер
        if (!sticker.cleaned) {
            const monitorRect = getMonitorRect(tableScale, deskLeft, deskTop, deskWidth);
            const stickerRect = getStickerRect(tableScale, monitorRect.x, monitorRect.y, monitorRect.w, monitorRect.h);
            if (mouseX >= stickerRect.x && mouseX <= stickerRect.x + stickerRect.w && mouseY >= stickerRect.y && mouseY <= stickerRect.y + stickerRect.h) {
                tooltipText = "Стикер (убрать)";
            }
        }
        // Стакан
        if (!tooltipText && !cup.cleaned) {
            const cupRect = getCupRect(tableScale, deskLeft, deskTop);
            if (mouseX >= cupRect.x && mouseX <= cupRect.x + cupRect.w && mouseY >= cupRect.y && mouseY <= cupRect.y + cupRect.h) {
                tooltipText = "Стакан с ручками и карандашами (убрать)";
            }
        }
        // Книги
        if (!tooltipText && !allTrashCleaned) {
            const booksRects = getBooksRects(tableScale, deskLeft, deskTop);
            for (let br of booksRects) {
                if (!br.book.cleaned && mouseX >= br.x && mouseX <= br.x + br.w && mouseY >= br.y && mouseY <= br.y + br.h) {
                    tooltipText = "Книги (убрать)";
                    break;
                }
            }
        }
        // Чашка кофе
        if (!tooltipText) {
            const baseCupW = 28, baseCupH = 24;
            const cupW = baseCupW * tableScale, cupH = baseCupH * tableScale;
            let cupX = deskLeft + 50 * tableScale, cupY = deskTop - cupH + 1 * tableScale;
            if (mouseX >= cupX && mouseX <= cupX + cupW && mouseY >= cupY && mouseY <= cupY + cupH) {
                tooltipText = "Чашка с кофе, которую вы принесли";
            }
        }
        // Монитор
        if (!tooltipText) {
            const monitorRect = getMonitorRect(tableScale, deskLeft, deskTop, deskWidth);
            if (mouseX >= monitorRect.x && mouseX <= monitorRect.x + monitorRect.w && mouseY >= monitorRect.y && mouseY <= monitorRect.y + monitorRect.h) {
                tooltipText = "Монитор";
            }
        }
        // Системный блок
        if (!tooltipText) {
            const pcRect = getPcRect(tableScale, deskLeft, deskWidth);
            if (mouseX >= pcRect.x && mouseX <= pcRect.x + pcRect.w && mouseY >= pcRect.y && mouseY <= pcRect.y + pcRect.h) {
                tooltipText = "Системный блок";
            }
        }
        // Флешка
        if (!tooltipText && flashDriveVisible && !isFlashDriveFound) {
            const flashRect = getFlashDriveRect(tableScale, deskLeft, deskTop, deskWidth);
            if (mouseX >= flashRect.x && mouseX <= flashRect.x + flashRect.w && mouseY >= flashRect.y && mouseY <= flashRect.y + flashRect.h) {
                tooltipText = "??? (посмотреть)";
            }
        }

        if (tooltipText) {
            tooltipDiv.style.display = 'block';
            tooltipDiv.style.left = (e.clientX + 15) + 'px';
            tooltipDiv.style.top = (e.clientY + 15) + 'px';
            tooltipDiv.innerText = tooltipText;
        } else {
            tooltipDiv.style.display = 'none';
        }
    }

    const distanceHint = document.getElementById('distanceHint');
    function updateHint() {
        if (!gameStarted) {
            distanceHint.innerText = '';
            return;
        }
        if (steps < MAX_STEPS) {
            distanceHint.innerText = `<Подойдите к столу>`;
        } else if (!allTrashCleaned) {
            distanceHint.innerText = `Нда, надо бы здесь всё убрать <Убрать лишние вещи>`;
        } else {
            distanceHint.innerText = `Ну вот, теперь получше`;
        }
    }

    function checkAllTrashCleaned() {
        const cupCleaned = cup.cleaned;
        const allBooksCleaned = books.every(b => b.cleaned);
        if (cupCleaned && allBooksCleaned && !allTrashCleaned) {
            allTrashCleaned = true;
            updateHint();
            render();
        }
    }

    function handleCanvasClick(e) {
        if (!gameStarted) return;
        if (steps < MAX_STEPS) {
            distanceHint.innerText = `Сначала подойдите ближе (W)`;
            setTimeout(() => updateHint(), 1000);
            return;
        }
        const rect = canvas.getBoundingClientRect();
        const scaleX = canvas.width / rect.width;
        const scaleY = canvas.height / rect.height;
        let mouseX = (e.clientX - rect.left) * scaleX;
        let mouseY = (e.clientY - rect.top) * scaleY;
        const { deskLeft, deskTop } = getScaledDeskParams(tableScale);
        const deskWidth = BASE_DESK_WIDTH * tableScale;

        // Стакан
        if (!cup.cleaned) {
            const cupRect = getCupRect(tableScale, deskLeft, deskTop);
            if (mouseX >= cupRect.x && mouseX <= cupRect.x + cupRect.w && mouseY >= cupRect.y && mouseY <= cupRect.y + cupRect.h) {
                cup.cleaned = true;
                checkAllTrashCleaned();
                render();
                updateHint();
                return;
            }
        }
        // Книги
        if (!allTrashCleaned) {
            const booksRects = getBooksRects(tableScale, deskLeft, deskTop);
            for (let br of booksRects) {
                if (!br.book.cleaned && mouseX >= br.x && mouseX <= br.x + br.w && mouseY >= br.y && mouseY <= br.y + br.h) {
                    br.book.cleaned = true;
                    checkAllTrashCleaned();
                    render();
                    updateHint();
                    return;
                }
            }
        }
        // Стикер
        if (!sticker.cleaned) {
            const monitorRect = getMonitorRect(tableScale, deskLeft, deskTop, deskWidth);
            const stickerRect = getStickerRect(tableScale, monitorRect.x, monitorRect.y, monitorRect.w, monitorRect.h);
            if (mouseX >= stickerRect.x && mouseX <= stickerRect.x + stickerRect.w && mouseY >= stickerRect.y && mouseY <= stickerRect.y + stickerRect.h) {
                sticker.cleaned = true;
                render();
                updateHint();
                return;
            }
        }
        // Флешка
        if (flashDriveVisible && !isFlashDriveFound && allTrashCleaned) {
            const flashRect = getFlashDriveRect(tableScale, deskLeft, deskTop, deskWidth);
            if (mouseX >= flashRect.x && mouseX <= flashRect.x + flashRect.w && mouseY >= flashRect.y && mouseY <= flashRect.y + flashRect.h) {
                isFlashDriveFound = true;
                flashDriveVisible = false;
                render();
                updateHint();
                document.getElementById('flashDriveStoryModal').style.display = 'flex';
                return;
            }
        }
    }

    function performStep() {
        if (!gameStarted) return false;
        if (!gameActive) return false;
        if (steps >= MAX_STEPS) return false;
        tableScale += SCALE_PER_STEP;
        steps++;
        shakeIntensity = 6;
        if (steps >= MAX_STEPS) {
            flashDriveVisible = true;
            updateHint();
        }
        render();
        return true;
    }

    function updateShake() {
        if (shakeIntensity > 0) {
            shakeOffset = (Math.random() - 0.5) * shakeIntensity;
            shakeIntensity *= 0.7;
            if (shakeIntensity < 0.5) {
                shakeOffset = 0;
                shakeIntensity = 0;
            }
        } else {
            shakeOffset = 0;
        }
    }

    function drawRoom() {
        const scale = tableScale;
        // Стена
        const grad = ctx.createLinearGradient(0, 0, 0, canvas.height);
        grad.addColorStop(0, "#d9e2e8");
        grad.addColorStop(1, "#b0c4d4");
        ctx.fillStyle = grad;
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        ctx.strokeStyle = "#95a5a6";
        ctx.lineWidth = 1;
        for (let i = 0; i < canvas.width; i += 60) {
            ctx.beginPath();
            ctx.moveTo(i, 0);
            ctx.lineTo(i, canvas.height);
            ctx.stroke();
        }

        // Пол
        ctx.fillStyle = "#7f8c8d";
        ctx.fillRect(0, FLOOR_Y, canvas.width, canvas.height - FLOOR_Y);
        ctx.fillStyle = "#5d6d6e";
        for (let y = 0; y < 3; y++) {
            ctx.fillRect(0, FLOOR_Y + 10 + y * 15, canvas.width, 5);
        }

        const { deskLeft, deskTop } = getScaledDeskParams(scale);
        const deskWidth = BASE_DESK_WIDTH * scale;
        const deskThick = BASE_DESK_THICK * scale;
        const legWidth = BASE_LEG_WIDTH * scale;
        const legHeight = BASE_LEG_HEIGHT * scale;
        const legY = deskTop + deskThick;

        const leftLegX = deskLeft + 20 * scale;
        const rightLegX = deskLeft + deskWidth - 20 * scale - legWidth;
        ctx.fillStyle = "#8B5A2B";
        ctx.fillRect(leftLegX, legY, legWidth, legHeight);
        ctx.fillRect(rightLegX, legY, legWidth, legHeight);

        ctx.fillStyle = "#A0522D";
        ctx.fillRect(deskLeft, deskTop, deskWidth, deskThick);
        ctx.fillStyle = "#C0733A";
        ctx.fillRect(deskLeft + 5*scale, deskTop + 2*scale, deskWidth - 10*scale, 4*scale);

        // Системный блок
        const pcRect = getPcRect(scale, deskLeft, deskWidth);
        ctx.fillStyle = "#2c3e50";
        ctx.fillRect(pcRect.x, pcRect.y, pcRect.w, pcRect.h);
        ctx.fillStyle = "#1a252f";
        ctx.fillRect(pcRect.x + 4*scale, pcRect.y + 4*scale, pcRect.w - 8*scale, pcRect.h - 8*scale);
        ctx.fillStyle = "#2ecc71";
        ctx.beginPath();
        ctx.arc(pcRect.x + pcRect.w - 12*scale, pcRect.y + 15*scale, 4*scale, 0, Math.PI*2);
        ctx.fill();
        ctx.fillStyle = "#e67e22";
        ctx.beginPath();
        ctx.arc(pcRect.x + pcRect.w - 25*scale, pcRect.y + 15*scale, 4*scale, 0, Math.PI*2);
        ctx.fill();

        // Монитор
        const monitorRect = getMonitorRect(scale, deskLeft, deskTop, deskWidth);
        ctx.fillStyle = "#2c3e50";
        ctx.fillRect(monitorRect.x + monitorRect.w*0.3, monitorRect.y + monitorRect.h - 8*scale, monitorRect.w*0.4, 10*scale);
        ctx.fillStyle = "#1e2a32";
        ctx.shadowBlur = 5;
        ctx.fillRect(monitorRect.x, monitorRect.y, monitorRect.w, monitorRect.h);
        const screenMargin = 10 * scale;
        ctx.fillStyle = "#0a141f";
        ctx.fillRect(monitorRect.x + screenMargin/2, monitorRect.y + screenMargin/2, monitorRect.w - screenMargin, monitorRect.h - screenMargin);
        ctx.fillStyle = "#2c6e9e55";
        ctx.fillRect(monitorRect.x + screenMargin, monitorRect.y + screenMargin, monitorRect.w - screenMargin*1.5, 18*scale);
        ctx.font = `${Math.floor(12 * scale)}px monospace`;
        ctx.fillStyle = "#7ef0ba";
        ctx.fillText(">_", monitorRect.x + 15*scale, monitorRect.y + monitorRect.h/2 + 6*scale);
        ctx.fillStyle = "#bbffdd";
        ctx.fillText("STR0Y_INVEST", monitorRect.x + 35*scale, monitorRect.y + monitorRect.h/2 + 6*scale);
        ctx.fillStyle = "#f1c40f";
        ctx.beginPath();
        ctx.arc(monitorRect.x + monitorRect.w - 12*scale, monitorRect.y + 10*scale, 3*scale, 0, Math.PI*2);
        ctx.fill();
        ctx.shadowBlur = 0;

        // Стикер
        if (!sticker.cleaned) {
            const stickerRect = getStickerRect(scale, monitorRect.x, monitorRect.y, monitorRect.w, monitorRect.h);
            ctx.fillStyle = "#ffeb3b";
            ctx.fillRect(stickerRect.x, stickerRect.y, stickerRect.w, stickerRect.h);
            ctx.fillStyle = "#000000";
            ctx.font = `${Math.floor(8 * scale)}px monospace`;
            ctx.fillText("для", stickerRect.x + 8*scale, stickerRect.y + 14*scale);
            ctx.fillText("нового", stickerRect.x + 5*scale, stickerRect.y + 24*scale);
            ctx.fillText("сотруд.", stickerRect.x + 5*scale, stickerRect.y + 34*scale);
        }

        // Чашка кофе
        const baseCupW = 28, baseCupH = 24;
        const cupW = baseCupW * scale, cupH = baseCupH * scale;
        let cupX = deskLeft + 50 * scale, cupY = deskTop - cupH + 1 * scale;
        if (cupX < 10) cupX = 10;
        ctx.fillStyle = "#e0e0e0";
        ctx.beginPath();
        ctx.ellipse(cupX + cupW/2, cupY + cupH - 2*scale, cupW/1.8, 4*scale, 0, 0, Math.PI*2);
        ctx.fill();
        ctx.fillStyle = "#c7b59b";
        ctx.fillRect(cupX, cupY, cupW, cupH - 3*scale);
        ctx.fillStyle = "#d6c5a8";
        ctx.beginPath();
        ctx.ellipse(cupX + cupW/2, cupY, cupW/2, 5*scale, 0, 0, Math.PI*2);
        ctx.fill();
        ctx.fillStyle = "#3e2723";
        ctx.beginPath();
        ctx.ellipse(cupX + cupW/2, cupY - 1*scale, cupW/2.5, 3*scale, 0, 0, Math.PI*2);
        ctx.fill();
        const now = Date.now() / 300;
        ctx.fillStyle = "rgba(255,255,240,0.5)";
        ctx.font = `${Math.floor(12 * scale)}px monospace`;
        ctx.fillText("☁", cupX + cupW*0.3, cupY - 6*scale + Math.sin(now)*2);
        ctx.fillText("☁", cupX + cupW*0.7, cupY - 11*scale + Math.cos(now+1)*2);

        // Стаканчик с ручками
        if (!cup.cleaned) {
            const cupRect = getCupRect(scale, deskLeft, deskTop);
            const w = cupRect.w, h = cupRect.h, x = cupRect.x, y = cupRect.y;
            ctx.fillStyle = "#ffffff";
            ctx.fillRect(x, y, w, h - 3*scale);
            ctx.fillStyle = "#ffffff";
            ctx.beginPath();
            ctx.ellipse(x + w/2, y + h - 3*scale, w/2, 4*scale, 0, 0, Math.PI*2);
            ctx.fill();
            ctx.fillStyle = "#ffffff";
            ctx.beginPath();
            ctx.ellipse(x + w/2, y, w/2, 5*scale, 0, 0, Math.PI*2);
            ctx.fill();
            ctx.fillStyle = "#d0d0d0";
            ctx.beginPath();
            ctx.ellipse(x + w/2, y, w/2 - 2*scale, 3*scale, 0, 0, Math.PI*2);
            ctx.fill();

            // Карандаш
            const pencilX = x + w * 0.2, pencilWidth = 3 * scale, pencilLength = h * 0.4, pencilTopY = y - pencilLength;
            ctx.fillStyle = "#d35400";
            ctx.fillRect(pencilX, pencilTopY, pencilWidth, pencilLength);
            ctx.fillStyle = "#f8bbd0";
            ctx.beginPath();
            ctx.ellipse(pencilX + pencilWidth/2, pencilTopY - 2*scale, pencilWidth/2 + 1*scale, 3*scale, 0, 0, Math.PI*2);
            ctx.fill();
            ctx.fillStyle = "#95a5a6";
            ctx.fillRect(pencilX - 1*scale, pencilTopY, pencilWidth + 2*scale, 4*scale);

            // Синяя ручка
            const pen2X = x + w * 0.45, pen2Length = h * 0.48, pen2TopY = y - pen2Length;
            ctx.fillStyle = "#3498db";
            ctx.fillRect(pen2X, pen2TopY, 3*scale, pen2Length);
            ctx.fillStyle = "#2980b9";
            ctx.fillRect(pen2X + 1*scale, pen2TopY, 1*scale, pen2Length);
            ctx.fillStyle = "#2980b9";
            ctx.fillRect(pen2X - 1*scale, pen2TopY, 5*scale, 8*scale);

            // Зелёная ручка
            const pen3X = x + w * 0.7, pen3Length = h * 0.4, pen3TopY = y - pen3Length;
            ctx.fillStyle = "#2ecc71";
            ctx.fillRect(pen3X, pen3TopY, 3*scale, pen3Length);
            ctx.fillStyle = "#27ae60";
            ctx.fillRect(pen3X + 1*scale, pen3TopY, 1*scale, pen3Length);
            ctx.fillStyle = "#27ae60";
            ctx.fillRect(pen3X - 1*scale, pen3TopY, 5*scale, 8*scale);
        }

        // Флешка
        if (flashDriveVisible && !isFlashDriveFound) {
            const flashRect = getFlashDriveRect(scale, deskLeft, deskTop, deskWidth);
            ctx.fillStyle = "#4a4a4a";
            ctx.fillRect(flashRect.x, flashRect.y, flashRect.w, flashRect.h);
            ctx.fillStyle = "#b0bec5";
            ctx.fillRect(flashRect.x + 4*scale, flashRect.y + 3*scale, 6*scale, flashRect.h - 6*scale);
            ctx.font = `bold ${Math.floor(7 * scale)}px monospace`;
            ctx.fillStyle = "#ffaa44";
            ctx.fillText("MARK", flashRect.x + 12*scale, flashRect.y + flashRect.h - 3*scale);
        }

        // Книги
        const activeBooks = books.filter(b => !b.cleaned);
        if (activeBooks.length > 0) {
            const booksRects = getBooksRects(scale, deskLeft, deskTop);
            for (let br of booksRects) {
                const x = br.x, y = br.y, w = br.w, h = br.h;
                ctx.fillStyle = br.book.color;
                ctx.fillRect(x, y, w, h);
                ctx.fillStyle = "#bcaaa4";
                const step = w / 4;
                for (let j = 1; j <= 3; j++) {
                    ctx.fillRect(x + j*step - 2*scale, y + 3*scale, 3*scale, h - 6*scale);
                }
            }
        }

        // Рамка на стене
        const frameX = canvas.width - 85;
        const frameY = 40;
        const frameW = 65;
        const frameH = 80;
        ctx.strokeStyle = "#34495e";
        ctx.lineWidth = 3;
        ctx.strokeRect(frameX, frameY, frameW, frameH);
        ctx.fillStyle = "#f8f9fa";
        ctx.fillRect(frameX + 4, frameY + 4, frameW - 8, frameH - 8);
        ctx.fillStyle = "#b0bec5";
        ctx.fillRect(frameX + 12, frameY + 12, frameW - 24, frameH - 30);
        ctx.fillStyle = "#546e7a";
        ctx.beginPath();
        ctx.arc(frameX + frameW/2, frameY + frameH/2, 12, 0, Math.PI*2);
        ctx.fill();
        ctx.fillStyle = "#ffcc80";
        ctx.beginPath();
        ctx.rect(frameX + frameW/2 - 5, frameY + frameH/2 + 5, 10, 10);
        ctx.fill();
    }

    function render() {
        ctx.save();
        if (shakeOffset !== 0) {
            ctx.translate(shakeOffset, shakeOffset * 0.4);
        }
        drawRoom();
        ctx.restore();
    }

    let stepLock = false;
    function onKeyPress(e) {
        if (!gameStarted) return;
        if (!gameActive) return;
        if (e.code === 'KeyW' || e.code === 'ArrowUp') {
            e.preventDefault();
            if (stepLock) return;
            if (steps < MAX_STEPS) {
                stepLock = true;
                performStep();
                setTimeout(() => { stepLock = false; }, stepCooldown);
            }
        }
    }

    function startMainGame() {
        window.location.href = '/account/';
    }

    // Обработчики модальных окон
    document.getElementById('startGameBtn').addEventListener('click', () => {
        document.getElementById('introModal').style.display = 'none';
        gameStarted = true;
        gameActive = true;
        updateHint();
        render();
    });

    document.getElementById('continueAfterFlashBtn').addEventListener('click', () => {
        document.getElementById('flashDriveStoryModal').style.display = 'none';
        startMainGame();
    });

    canvas.addEventListener('click', handleCanvasClick);
    canvas.addEventListener('mousemove', onMouseMove);
    document.addEventListener('keydown', onKeyPress);

    function animationLoop() {
        updateShake();
        render();
        requestAnimationFrame(animationLoop);
    }

    window.addEventListener('load', () => {
        document.getElementById('introModal').style.display = 'flex';
        updateHint();
        render();
        animationLoop();
    });
})();