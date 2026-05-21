/* ================================================================================
   main.js — RuralLearn Platform JavaScript
   Features: Dark Mode, Language Toggle, AI Chatbot, Accessibility, Animations
================================================================================ */

// ── Theme (Dark/Light Mode) ────────────────────────────────────────────────────
function toggleTheme() {
  const html = document.documentElement;
  const icon = document.getElementById('themeIcon');
  if (html.getAttribute('data-theme') === 'dark') {
    html.setAttribute('data-theme', 'light');
    localStorage.setItem('theme', 'light');
    if (icon) { icon.classList.remove('bi-sun-fill'); icon.classList.add('bi-moon-stars-fill'); }
  } else {
    html.setAttribute('data-theme', 'dark');
    localStorage.setItem('theme', 'dark');
    if (icon) { icon.classList.remove('bi-moon-stars-fill'); icon.classList.add('bi-sun-fill'); }
  }
}

// Apply saved theme on load
(function() {
  const saved = localStorage.getItem('theme') || 'light';
  document.documentElement.setAttribute('data-theme', saved);
  const icon = document.getElementById('themeIcon');
  if (icon && saved === 'dark') {
    icon.classList.remove('bi-moon-stars-fill');
    icon.classList.add('bi-sun-fill');
  }
})();


// ── Language Toggle ────────────────────────────────────────────────────────────
const TRANSLATIONS = {
  en: {
    'nav_home': 'Home', 'nav_quizzes': 'Quizzes', 'nav_dashboard': 'Dashboard',
    'start_quiz': 'Start Quiz', 'submit': 'Submit', 'next': 'Next', 'prev': 'Previous',
    'score': 'Score', 'correct': 'Correct', 'wrong': 'Wrong',
    'welcome': 'Welcome', 'logout': 'Logout',
  },
  hi: {
    'nav_home': 'होम', 'nav_quizzes': 'प्रश्नोत्तरी', 'nav_dashboard': 'डैशबोर्ड',
    'start_quiz': 'प्रश्नोत्तरी शुरू करें', 'submit': 'जमा करें', 'next': 'अगला', 'prev': 'पिछला',
    'score': 'अंक', 'correct': 'सही', 'wrong': 'गलत',
    'welcome': 'स्वागत है', 'logout': 'लॉग आउट',
  },
  kn: {
    'nav_home': 'ಮನೆ', 'nav_quizzes': 'ರಸಪ್ರಶ್ನೆ', 'nav_dashboard': 'ಡ್ಯಾಶ್‌ಬೋರ್ಡ್',
    'start_quiz': 'ರಸಪ್ರಶ್ನೆ ಪ್ರಾರಂಭಿಸಿ', 'submit': 'ಸಲ್ಲಿಸಿ', 'next': 'ಮುಂದೆ', 'prev': 'ಹಿಂದೆ',
    'score': 'ಅಂಕ', 'correct': 'ಸರಿ', 'wrong': 'ತಪ್ಪು',
    'welcome': 'ಸ್ವಾಗತ', 'logout': 'ಲಾಗ್ ಔಟ್',
  }
};

function setLanguage(lang) {
  localStorage.setItem('language', lang);
  const label = document.getElementById('langLabel');
  if (label) label.textContent = lang.toUpperCase();

  // Apply translations to elements with data-i18n attributes
  document.querySelectorAll('[data-i18n]').forEach(el => {
    const key = el.getAttribute('data-i18n');
    if (TRANSLATIONS[lang] && TRANSLATIONS[lang][key]) {
      el.textContent = TRANSLATIONS[lang][key];
    }
  });

  // Store preference via API
  fetch('/api/set-language', {
    method: 'POST',
    headers: {'Content-Type':'application/json'},
    body: JSON.stringify({ language: lang })
  }).catch(() => {});
}

// Apply saved language
(function() {
  const lang = localStorage.getItem('language') || 'en';
  const label = document.getElementById('langLabel');
  if (label) label.textContent = lang.toUpperCase();
})();


// ── Low Bandwidth Mode ─────────────────────────────────────────────────────────
function toggleLowBandwidth() {
  document.body.classList.toggle('low-bandwidth');
  const on = document.body.classList.contains('low-bandwidth');
  localStorage.setItem('lowBandwidth', on ? '1' : '0');
}

(function() {
  if (localStorage.getItem('lowBandwidth') === '1') {
    document.body.classList.add('low-bandwidth');
  }
})();


// ── Large Font Mode ────────────────────────────────────────────────────────────
function toggleLargeFont() {
  document.body.classList.toggle('large-font');
  const on = document.body.classList.contains('large-font');
  localStorage.setItem('largeFont', on ? '1' : '0');
}

(function() {
  if (localStorage.getItem('largeFont') === '1') {
    document.body.classList.add('large-font');
  }
})();


// ── Scroll Fade Animations ─────────────────────────────────────────────────────
(function() {
  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
      }
    });
  }, { threshold: 0.15 });

  document.querySelectorAll('.fade-in-up').forEach(el => observer.observe(el));
})();


// ── AI Chatbot ─────────────────────────────────────────────────────────────────
function initChatbot() {
  // Inject chatbot UI if not present
  if (document.getElementById('chatbotBtn')) return;

  const chatBtn = document.createElement('button');
  chatBtn.id = 'chatbotBtn';
  chatBtn.className = 'chatbot-btn';
  chatBtn.innerHTML = '🤖';
  chatBtn.title = 'Ask your AI Tutor';
  chatBtn.onclick = toggleChatbot;
  document.body.appendChild(chatBtn);

  const chatWindow = document.createElement('div');
  chatWindow.id = 'chatWindow';
  chatWindow.className = 'chatbot-window';
  chatWindow.innerHTML = `
    <div class="chatbot-header">🤖 AI Study Tutor · RuralLearn</div>
    <div class="chatbot-messages" id="chatMessages">
      <div class="chat-msg bot">👋 Hello! I'm your AI tutor. Ask me anything about your studies — Math, Science, English, or any quiz topic!</div>
    </div>
    <div class="chatbot-input">
      <input type="text" id="chatInput" placeholder="Ask a question..." onkeydown="if(event.key==='Enter')sendChat()">
      <button onclick="sendChat()">➤</button>
    </div>
  `;
  document.body.appendChild(chatWindow);
}

function toggleChatbot() {
  const win = document.getElementById('chatWindow');
  if (win) win.classList.toggle('open');
}

async function sendChat() {
  const input = document.getElementById('chatInput');
  const messages = document.getElementById('chatMessages');
  const text = input.value.trim();
  if (!text) return;

  // Add user message
  const userMsg = document.createElement('div');
  userMsg.className = 'chat-msg user';
  userMsg.textContent = text;
  messages.appendChild(userMsg);
  input.value = '';
  messages.scrollTop = messages.scrollHeight;

  // Loading indicator
  const loader = document.createElement('div');
  loader.className = 'chat-msg bot';
  loader.textContent = '⏳ Thinking...';
  messages.appendChild(loader);

  try {
    const response = await fetch('https://api.anthropic.com/v1/messages', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        model: 'claude-sonnet-4-20250514',
        max_tokens: 300,
        system: `You are a friendly, encouraging AI tutor for rural Indian students (Class 6–12). 
                 Keep answers concise, simple, and in easy English. 
                 Use emojis to be engaging. Focus on academic topics: Math, Science, English, History, Geography, and logical reasoning. 
                 If asked non-academic questions, gently redirect to studying.
                 Always end with an encouraging note for rural students.`,
        messages: [{ role: 'user', content: text }]
      })
    });
    const data = await response.json();
    const reply = data.content?.[0]?.text || "I couldn't get an answer. Please check your connection!";
    loader.textContent = reply;
  } catch (err) {
    loader.textContent = "📵 I'm offline right now. Try again when internet is available!";
  }
  messages.scrollTop = messages.scrollHeight;
}


// ── Text-to-Speech (Read Aloud) ────────────────────────────────────────────────
function readAloud(text) {
  if (!('speechSynthesis' in window)) {
    alert('Text-to-speech not supported on this device.');
    return;
  }
  window.speechSynthesis.cancel();
  const utter = new SpeechSynthesisUtterance(text);
  utter.lang = 'en-IN';
  utter.rate = 0.9;
  window.speechSynthesis.speak(utter);
}

// Add read-aloud buttons to quiz questions
function addReadAloud() {
  document.querySelectorAll('.q-text').forEach(el => {
    const btn = document.createElement('button');
    btn.innerHTML = '🔊';
    btn.title = 'Read aloud';
    btn.style.cssText = 'border:none;background:none;cursor:pointer;font-size:1rem;margin-left:8px;opacity:0.6;transition:opacity 0.2s';
    btn.onmouseenter = () => btn.style.opacity = '1';
    btn.onmouseleave = () => btn.style.opacity = '0.6';
    btn.onclick = () => readAloud(el.textContent);
    el.appendChild(btn);
  });
}


// ── Progress Bar Animation ─────────────────────────────────────────────────────
function animateProgressBars() {
  document.querySelectorAll('[data-width]').forEach(bar => {
    const w = bar.getAttribute('data-width');
    setTimeout(() => { bar.style.width = w + '%'; }, 200);
  });
}


// ── Alert Auto-dismiss ─────────────────────────────────────────────────────────
(function() {
  setTimeout(() => {
    document.querySelectorAll('.alert.fade.show').forEach(alert => {
      const bsAlert = bootstrap.Alert.getInstance(alert);
      if (bsAlert) bsAlert.close();
    });
  }, 5000);
})();


// ── Initialize on DOM ready ────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', function() {
  initChatbot();
  addReadAloud();
  animateProgressBars();

  // Tooltip initialization
  document.querySelectorAll('[title]').forEach(el => {
    try { new bootstrap.Tooltip(el); } catch(e) {}
  });

  console.log('%c🌾 RuralLearn Platform', 'color:#10b981;font-size:1.2rem;font-weight:800;');
  console.log('%cEmpowering Rural India Through AI Education', 'color:#3b82f6;font-size:0.85rem');
});
