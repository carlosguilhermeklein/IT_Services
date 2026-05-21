// Aguarda DOM estar carregado
document.addEventListener('DOMContentLoaded', () => {
  // --- PWA Service Worker Registration ---
  if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('service-worker.js').catch(err => {
      console.log('SW registration failed:', err);
    });
  }

  // --- Clock Widget ---
  const clockWidget = document.getElementById('clockWidget');
  function updateClock() {
    if (!clockWidget) return;
    const now = new Date();
    const dateStr = now.toLocaleDateString('pt-BR');
    const hours = now.getHours().toString().padStart(2, '0');
    const minutes = now.getMinutes().toString().padStart(2, '0');
    
    clockWidget.textContent = `${dateStr} ${hours}:${minutes}`;
  }
  setInterval(updateClock, 1000);
  updateClock();

  // --- Theme Toggles (Light/Dark & Hacker) ---
  const root = document.documentElement;
  const themeToggleCheckbox = document.getElementById('theme-toggle');
  const hackerToggleBtn = document.getElementById('hacker-toggle');
  const scanline = document.getElementById('scanline');
  
  // States
  let currentTheme = localStorage.getItem('theme') || (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
  let isHacker = localStorage.getItem('hackerMode') === 'true';

  // --- Matrix Rain ---
  let matrixCanvas = document.getElementById('matrixCanvas');
  if (!matrixCanvas) {
    matrixCanvas = document.createElement('canvas');
    matrixCanvas.id = 'matrixCanvas';
    matrixCanvas.style.cssText = 'position:fixed;top:0;left:0;width:100%;height:100%;z-index:0;pointer-events:none;opacity:0;transition:opacity 1s ease;';
    document.body.insertBefore(matrixCanvas, document.body.firstChild);
  }
  const matrixCtx = matrixCanvas.getContext('2d');
  let matrixAnimId = null;
  const matrixChars = 'アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲン0123456789ABCDEF';
  let matrixDrops = [];

  function initMatrix() {
    matrixCanvas.width  = window.innerWidth;
    matrixCanvas.height = window.innerHeight;
    const cols = Math.floor(matrixCanvas.width / 16);
    matrixDrops = Array.from({ length: cols }, () => Math.floor(Math.random() * -50));
  }

  function drawMatrix() {
    matrixCtx.fillStyle = 'rgba(0,0,0,0.05)';
    matrixCtx.fillRect(0, 0, matrixCanvas.width, matrixCanvas.height);
    matrixCtx.font = '14px monospace';
    matrixDrops.forEach((y, i) => {
      const char = matrixChars[Math.floor(Math.random() * matrixChars.length)];
      matrixCtx.fillStyle = '#afffaf';
      matrixCtx.fillText(char, i * 16, y * 16);
      matrixCtx.fillStyle = '#00ff41';
      matrixCtx.fillText(matrixChars[Math.floor(Math.random() * matrixChars.length)], i * 16, (y - 1) * 16);
      if (y * 16 > matrixCanvas.height && Math.random() > 0.975) matrixDrops[i] = 0;
      matrixDrops[i]++;
    });
    matrixAnimId = requestAnimationFrame(drawMatrix);
  }

  function startMatrix() {
    initMatrix();
    matrixCanvas.style.opacity = '0.18';
    if (!matrixAnimId) drawMatrix();
  }

  function stopMatrix() {
    matrixCanvas.style.opacity = '0';
    if (matrixAnimId) { cancelAnimationFrame(matrixAnimId); matrixAnimId = null; }
    setTimeout(() => matrixCtx.clearRect(0, 0, matrixCanvas.width, matrixCanvas.height), 1000);
  }

  window.addEventListener('resize', () => { if (matrixAnimId) initMatrix(); });

  function applyTheme() {
    root.classList.remove('dark-theme', 'terminal-theme');
    if (scanline) scanline.classList.add('hidden');
    if (isHacker) {
      root.classList.add('terminal-theme');
      if (scanline) scanline.classList.remove('hidden');
      if (themeToggleCheckbox) themeToggleCheckbox.checked = true;
      startMatrix();
    } else {
      stopMatrix();
      if (currentTheme === 'dark') {
        root.classList.add('dark-theme');
        if (themeToggleCheckbox) themeToggleCheckbox.checked = true;
      } else {
        if (themeToggleCheckbox) themeToggleCheckbox.checked = false;
      }
    }
  }

  applyTheme();

  if (themeToggleCheckbox) {
    themeToggleCheckbox.addEventListener('change', () => {
      if (isHacker) {
        isHacker = false;
        localStorage.setItem('hackerMode', 'false');
      }
      currentTheme = themeToggleCheckbox.checked ? 'dark' : 'light';
      localStorage.setItem('theme', currentTheme);
      applyTheme();
    });
  }

  if (hackerToggleBtn) {
    hackerToggleBtn.addEventListener('click', () => {
      isHacker = !isHacker;
      localStorage.setItem('hackerMode', isHacker.toString());
      applyTheme();
    });
  }

  // --- News Ticker ---
  const newsTicker = document.getElementById('newsTicker');
  async function fetchNews() {
    if (!newsTicker) return;
    try {
      // Busca os dois feeds em paralelo
      const [resCanaltech, resOlhar] = await Promise.all([
        fetch('https://api.rss2json.com/v1/api.json?rss_url=https://canaltech.com.br/rss/seguranca/'),
        fetch('https://api.rss2json.com/v1/api.json?rss_url=https://olhardigital.com.br/editorias/seguranca/feed/')
      ]);

      const [dataCanaltech, dataOlhar] = await Promise.all([
        resCanaltech.json(),
        resOlhar.json()
      ]);

      const items = [];

      // Pega 20 do Canaltech
      if (dataCanaltech.status === 'ok') {
        dataCanaltech.items.slice(0, 20).forEach(item => {
          items.push({ title: item.title, link: item.link, source: 'Canaltech' });
        });
      }

      // Pega 20 do Olhar Digital
      if (dataOlhar.status === 'ok') {
        dataOlhar.items.slice(0, 20).forEach(item => {
          items.push({ title: item.title, link: item.link, source: 'Olhar Digital' });
        });
      }

      if (items.length > 0) {
        // Embaralha para misturar os portais
        items.sort(() => Math.random() - 0.5);

        const headlines = items.map(item => {
          const domain = item.source === 'Canaltech' ? 'canaltech.com.br' : 'olhardigital.com.br';
          const favicon = `https://www.google.com/s2/favicons?domain=${domain}&sz=16`;
          return `<a href="${item.link}" target="_blank" rel="noopener" style="color: inherit; text-decoration: none; transition: color 0.2s; display:inline-flex; align-items:center; gap:5px;" onmouseover="this.style.color='var(--accent)'" onmouseout="this.style.color='inherit'"><img src="${favicon}" style="width:14px;height:14px;border-radius:3px;vertical-align:middle;flex-shrink:0;" onerror="this.style.display='none'"> ${item.title}</a>`;
        }).join(' &nbsp;&nbsp; | &nbsp;&nbsp; ');

        newsTicker.innerHTML = `<span><span class="news-dot"></span>${headlines}</span>`;
      }
    } catch (err) {
      console.log('Falha ao buscar notícias', err);
    }
  }
  fetchNews();
  // Atualiza as notícias a cada 30 minutos
  setInterval(fetchNews, 30 * 60 * 1000);

  // --- Widget de Clima: Imigrante/RS + Porto Alegre/RS ---
  async function fetchWeather() {
    const widget = document.getElementById('weatherWidget');
    if (!widget) return;

    const getIcon = (c) => {
      if (c === 0)  return '☀️';
      if (c <= 3)   return '🌤️';
      if (c <= 48)  return '☁️';
      if (c <= 67)  return '🌧️';
      if (c <= 77)  return '❄️';
      if (c <= 82)  return '🌦️';
      return '⛈️';
    };

    try {
      const [resImi, resPoa] = await Promise.all([
        fetch('https://api.open-meteo.com/v1/forecast?latitude=-29.37&longitude=-51.73&current=temperature_2m,weather_code&timezone=America%2FSao_Paulo'),
        fetch('https://api.open-meteo.com/v1/forecast?latitude=-30.0346&longitude=-51.2177&current=temperature_2m,weather_code&timezone=America%2FSao_Paulo')
      ]);
      const [dataImi, dataPoa] = await Promise.all([resImi.json(), resPoa.json()]);

      const tempImi = Math.round(dataImi.current.temperature_2m);
      const tempPoa = Math.round(dataPoa.current.temperature_2m);
      const iconImi = getIcon(dataImi.current.weather_code);
      const iconPoa = getIcon(dataPoa.current.weather_code);

      widget.innerHTML = `
        <span style="display:inline-flex;align-items:center;gap:4px;">${iconImi} <strong>${tempImi}°C</strong> <span style="font-size:0.75em;opacity:0.65;">Imigrante</span></span>
        <span style="opacity:0.3; margin:0 4px;">|</span>
        <span style="display:inline-flex;align-items:center;gap:4px;">${iconPoa} <strong>${tempPoa}°C</strong> <span style="font-size:0.75em;opacity:0.65;">Porto Alegre</span></span>
      `;
      widget.style.color = 'var(--text-primary)';
    } catch(e) {
      widget.innerHTML = '🌡️ --°C';
    }
  }
  fetchWeather();
  setInterval(fetchWeather, 10 * 60 * 1000);

  // --- Stagger Load Animation ---
  const cards = document.querySelectorAll('.stagger-load');
  cards.forEach((card, index) => {
    card.style.animationDelay = `${index * 0.05}s`;
  });

  // --- Status Checker (Ping/Health via Image) ---
  function checkServiceStatus(card) {
    const checkUrl = card.getAttribute('data-checkurl');
    const dot = card.querySelector('.status-dot');
    if (!checkUrl || !dot) return;

    // Remove estado atual
    dot.classList.remove('online', 'offline', 'unknown');

    const img = new Image();
    let isFinished = false;

    // Timeout de 3 segundos
    const timer = setTimeout(() => {
      if (!isFinished) {
        isFinished = true;
        dot.classList.add('offline');
        img.src = ""; // Cancela load
      }
    }, 3000);

    img.onload = () => {
      if (!isFinished) {
        isFinished = true;
        clearTimeout(timer);
        dot.classList.add('online');
      }
    };

    img.onerror = () => {
      if (!isFinished) {
        isFinished = true;
        clearTimeout(timer);
        // Mesmo se der erro (ex: 401, CORS, 404), o servidor está UP porque respondeu HTTP!
        // Só é offline se der timeout (servidor desligado ou firewall bloqueando)
        dot.classList.add('online');
      }
    };

    // Cache buster para evitar falso positivo do cache do navegador
    img.src = checkUrl + '?t=' + new Date().getTime();
  }

  // Iniciar checagem em background
  setTimeout(() => {
    document.querySelectorAll('.service-card[data-checkurl]').forEach(checkServiceStatus);
  }, 1000);

  // --- Most Used (Favorites) Logic ---
  const favoritesSection = document.getElementById('favorites-section');
  const favoritesGrid = document.getElementById('favorites-grid');
  
  function updateFavorites() {
    if (!favoritesGrid) return;
    const stats = JSON.parse(localStorage.getItem('serviceClicks') || '{}');
    const sortedIds = Object.keys(stats).sort((a, b) => stats[b] - stats[a]).slice(0, 4);
    
    if (sortedIds.length > 0 && Math.max(...Object.values(stats)) > 0) {
      favoritesGrid.innerHTML = '';
      sortedIds.forEach(id => {
        const originalCard = document.querySelector(`#main-services-grid .service-card[data-id="${id}"]`);
        if (originalCard) {
          const clone = originalCard.cloneNode(true);
          clone.style.animationDelay = '0s';
          clone.addEventListener('click', () => registerClick(id));
          favoritesGrid.appendChild(clone);
          
          // Re-checa status do clone
          checkServiceStatus(clone);
        }
      });
      favoritesSection.style.display = 'block';
    } else {
      favoritesSection.style.display = 'none';
    }
  }

  function registerClick(id) {
    if (!id) return;
    const stats = JSON.parse(localStorage.getItem('serviceClicks') || '{}');
    stats[id] = (stats[id] || 0) + 1;
    localStorage.setItem('serviceClicks', JSON.stringify(stats));
  }

  document.querySelectorAll('#main-services-grid .service-card').forEach(card => {
    card.addEventListener('click', () => {
      const id = card.getAttribute('data-id');
      registerClick(id);
    });
  });
  updateFavorites();

  // --- Search Logic ---
  const searchInput = document.getElementById('searchInput');
  const mainGridCards = document.querySelectorAll('#main-services-grid .service-card');
  const categoryTabs = document.querySelectorAll('.tab-btn:not(.tools-btn)');

  let currentCategory = 'all';
  let searchTerm = '';

  function filterCards() {
    mainGridCards.forEach(card => {
      const title = card.querySelector('.service-name')?.textContent.toLowerCase() || '';
      const desc = card.querySelector('.service-desc')?.textContent.toLowerCase() || '';
      const category = card.getAttribute('data-category') || 'outros';

      const matchesSearch = title.includes(searchTerm) || desc.includes(searchTerm);
      const matchesCategory = currentCategory === 'all' || category === currentCategory;

      if (matchesSearch && matchesCategory) {
        card.classList.remove('hidden-item');
      } else {
        card.classList.add('hidden-item');
      }
    });

    const mainGrid = document.getElementById('main-services-grid');
    if (currentCategory === 'favoritos') {
      if (mainGrid) mainGrid.style.display = 'none';
      if (favoritesSection) favoritesSection.style.display = 'block';
    } else {
      if (mainGrid) mainGrid.style.display = 'grid';
      if (currentCategory === 'all') updateFavorites();
      else if (favoritesSection) favoritesSection.style.display = 'none';
    }
  }

  if (searchInput) {
    searchInput.addEventListener('input', (e) => {
      searchTerm = e.target.value.toLowerCase();
      filterCards();
    });
  }

  categoryTabs.forEach(tab => {
    tab.addEventListener('click', () => {
      categoryTabs.forEach(t => t.classList.remove('active'));
      tab.classList.add('active');
      currentCategory = tab.getAttribute('data-filter');
      filterCards();
    });
  });

  // --- Modal Logic (General) ---
  const modal = document.getElementById('modal');
  const modalBody = document.getElementById('modal-body');
  const modalCloseBtn = document.getElementById('modal-close');

  function openModal(contentHTML) {
    modalBody.innerHTML = contentHTML;
    modal.classList.remove('hidden');
  }

  if (modalCloseBtn) {
    modalCloseBtn.addEventListener('click', () => {
      modal.classList.add('hidden');
      modalBody.innerHTML = '';
    });
  }

  if (modal) {
    modal.addEventListener('click', event => {
      if (event.target === modal) modalCloseBtn.click();
    });
  }

  // --- Submenu Modals ---
  document.querySelectorAll('.has-submenu').forEach(card => {
    card.addEventListener('click', event => {
      event.preventDefault();
      const options = JSON.parse(card.getAttribute('data-options') || '[]');
      const cardsHTML = options.map(({ label, url }) => (
        `<a href="${url}" target="_blank" rel="noopener" class="service-card">
           <div class="card-content" style="height: auto; padding: 20px;">
             <span class="service-name">${label}</span>
           </div>
         </a>`
      )).join('');
      openModal(`<div class="services-grid modal-grid">${cardsHTML}</div>`);
    });
  });

  // --- IT Tools Modal (Gerador de Senha e Base64) ---
  const toolsBtn = document.getElementById('toolsBtn');
  if (toolsBtn) {
    toolsBtn.addEventListener('click', () => {
      const toolsHTML = `
        <h2 class="section-title">🛠️ Ferramentas da TI</h2>
        <div class="tools-container">
          
          <div class="tool-box">
            <h3>Gerador de Senhas Seguras</h3>
            <div class="tool-input-group">
              <input type="number" id="pwd-length" value="16" min="8" max="64" title="Tamanho">
              <button class="tool-btn" id="generate-pwd-btn">Gerar Senha</button>
            </div>
            <input type="text" id="pwd-result" readonly placeholder="Senha gerada..." style="width: 100%; padding: 15px; border-radius: 8px; border: 1px solid var(--card-border); background: var(--bg-primary); color: var(--text-primary); font-family: monospace; font-size: 1.2rem; text-align: center;">
          </div>

          <div class="tool-box">
            <h3>Base64 Encode / Decode</h3>
            <div class="tool-input-group">
              <input type="text" id="base64-input" placeholder="Cole o texto aqui...">
              <button class="tool-btn" id="encode-btn" style="background: #8b5cf6;">Codificar</button>
              <button class="tool-btn" id="decode-btn" style="background: #f59e0b;">Decodificar</button>
            </div>
            <input type="text" id="base64-result" readonly placeholder="Resultado..." style="width: 100%; padding: 15px; border-radius: 8px; border: 1px solid var(--card-border); background: var(--bg-primary); color: var(--text-primary); font-family: monospace; font-size: 1rem;">
          </div>

          <div class="tool-box">
            <h3>🔍 Verificador de Vazamento</h3>
            <p style="font-size: 0.85rem; color: var(--text-secondary); margin-bottom: 12px;">Verifique se uma senha ou e-mail já foram expostos em ataques. <strong>A senha nunca sai do seu computador</strong> (tecnologia k-anonymity).</p>
            <div class="tool-input-group">
              <input type="password" id="breach-pwd-input" placeholder="Digite uma senha para verificar..." style="flex:1;">
              <button class="tool-btn" id="check-pwd-btn" style="background: #ef4444;">🔐 Checar Senha</button>
            </div>
            <div id="breach-pwd-result" style="margin-top: 10px; padding: 12px; border-radius: 8px; display:none; font-weight: 600;"></div>
            <hr style="border-color: var(--card-border); margin: 16px 0;">
            <div class="tool-input-group">
              <input type="email" id="breach-email-input" placeholder="Digite um e-mail corporativo..." style="flex:1;">
              <button class="tool-btn" id="check-email-btn" style="background: #f97316;">📧 Checar E-mail</button>
            </div>
            <div id="breach-email-result" style="margin-top: 10px; padding: 12px; border-radius: 8px; display:none; font-weight: 600;"></div>
          </div>

          <div class="tool-box">
            <h3>🌐 Ferramentas de Redes Avançadas</h3>
            <p style="font-size: 0.85rem; color: var(--text-secondary); margin-bottom: 12px;">Acesso rápido ao Scanner de Rede, Ping, Wake-on-LAN e Painel de Monitoramento (Uptime) dos servidores.</p>
            <div style="display: flex; gap: 10px; margin-top: 10px;">
              <a href="/ferramentas" class="tool-btn" style="flex: 1; text-align: center; text-decoration: none; background: #2563eb;">Ferramentas de Redes</a>
              <a href="/monitoramento" class="tool-btn" style="flex: 1; text-align: center; text-decoration: none; background: #059669;">Painel de Monitoramento</a>
            </div>
          </div>

        </div>
      `;
      openModal(toolsHTML);

      // Eventos do Modal
      const pwdLen = document.getElementById('pwd-length');
      const pwdRes = document.getElementById('pwd-result');
      document.getElementById('generate-pwd-btn').addEventListener('click', () => {
        const chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*()_+~`|}{[]:;?><,./-=";
        let password = "";
        for (let i = 0; i < pwdLen.value; i++) {
          password += chars.charAt(Math.floor(Math.random() * chars.length));
        }
        pwdRes.value = password;
        pwdRes.select();
        document.execCommand("copy"); // Copia automático
        pwdRes.value = password + " (Copiado!)";
        setTimeout(() => pwdRes.value = password, 2000);
      });

      const b64In = document.getElementById('base64-input');
      const b64Out = document.getElementById('base64-result');
      document.getElementById('encode-btn').addEventListener('click', () => {
        try { b64Out.value = btoa(b64In.value); } catch(e) { b64Out.value = "Erro na entrada."; }
      });
      document.getElementById('decode-btn').addEventListener('click', () => {
        try { b64Out.value = atob(b64In.value); } catch(e) { b64Out.value = "Base64 Inválido."; }
      });

      // --- Verificador de Vazamento de Senha (HIBP k-anonymity) ---
      document.getElementById('check-pwd-btn').addEventListener('click', async () => {
        const pwd = document.getElementById('breach-pwd-input').value;
        const resultEl = document.getElementById('breach-pwd-result');
        if (!pwd) return;
        
        resultEl.style.display = 'block';
        resultEl.textContent = '⏳ Verificando...';
        resultEl.style.background = 'rgba(100,100,100,0.2)';
        resultEl.style.color = 'var(--text-primary)';

        try {
          // Gera o hash SHA-1 da senha localmente
          const msgBuffer = new TextEncoder().encode(pwd);
          const hashBuffer = await crypto.subtle.digest('SHA-1', msgBuffer);
          const hashArray = Array.from(new Uint8Array(hashBuffer));
          const hashHex = hashArray.map(b => b.toString(16).padStart(2, '0')).join('').toUpperCase();
          
          // Envia apenas os 5 primeiros caracteres do hash (k-anonymity)
          const prefix = hashHex.slice(0, 5);
          const suffix = hashHex.slice(5);
          
          const response = await fetch(`https://api.pwnedpasswords.com/range/${prefix}`);
          const text = await response.text();
          
          // Verifica se o sufixo do nosso hash está na lista retornada
          const lines = text.split('\n');
          const found = lines.find(line => line.startsWith(suffix));
          
          if (found) {
            const count = found.split(':')[1].trim();
            resultEl.textContent = `🚨 ATENÇÃO: Esta senha foi exposta ${parseInt(count).toLocaleString('pt-BR')} vez(es) em vazamentos! Troque imediatamente!`;
            resultEl.style.background = 'rgba(239,68,68,0.2)';
            resultEl.style.color = '#ef4444';
          } else {
            resultEl.textContent = '✅ Boa notícia! Esta senha não foi encontrada em nenhum vazamento conhecido.';
            resultEl.style.background = 'rgba(34,197,94,0.2)';
            resultEl.style.color = '#22c55e';
          }
        } catch (err) {
          resultEl.textContent = '⚠️ Erro ao verificar. Cheque a conexão com a internet.';
          resultEl.style.background = 'rgba(245,158,11,0.2)';
          resultEl.style.color = '#f59e0b';
        }
      });

      // --- Verificador de E-mail (abre HIBP no browser) ---
      document.getElementById('check-email-btn').addEventListener('click', () => {
        const email = document.getElementById('breach-email-input').value.trim();
        const resultEl = document.getElementById('breach-email-result');
        if (!email) return;
        resultEl.style.display = 'block';
        resultEl.style.background = 'rgba(59,130,246,0.15)';
        resultEl.style.color = 'var(--accent)';
        resultEl.innerHTML = `🔗 Abrindo verificação para <strong>${email}</strong> no HaveIBeenPwned...`;
        setTimeout(() => {
          window.open(`https://haveibeenpwned.com/account/${encodeURIComponent(email)}`, '_blank');
        }, 800);
      });
    });
  }

  // --- Lógica do Chatbot IA (Pop-up Alternativo) ---
  const aiChatBtn = document.getElementById('aiChatBtn');

  if (aiChatBtn) {
    aiChatBtn.addEventListener('click', () => {
      // Abre a IA em uma janela pop-up dimensionada (estilo aplicativo)
      const width = 450;
      const height = 700;
      const left = (screen.width / 2) - (width / 2);
      const top = (screen.height / 2) - (height / 2);
      
      window.open(
        'http://ia.gotalimpa.com.br', 
        'ChatbotIA', 
        `width=${width},height=${height},top=${top},left=${left},toolbar=no,menubar=no,scrollbars=yes,resizable=yes`
      );
    });
  }

});