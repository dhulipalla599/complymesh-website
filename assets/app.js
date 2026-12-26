/* ComplyMesh website demo. Everything runs locally; no network calls.
   The link assessor below is a simplified demo of the product's heuristic
   approach, not a guarantee that every malicious link is caught. */
(function () {
  'use strict';

  var TRUSTED = ['github.com', 'google.com', 'microsoft.com', 'apple.com',
    'amazon.com', 'paypal.com', 'openai.com', 'chatgpt.com', 'claude.ai',
    'anthropic.com', 'linkedin.com', 'wikipedia.org', 'microsoftonline.com',
    'live.com', 'office.com', 'bankofamerica.com', 'chase.com',
    'wellsfargo.com', 'netflix.com', 'facebook.com', 'instagram.com',
    'coinbase.com'];
  var BRANDS = ['paypal', 'google', 'microsoft', 'apple', 'amazon', 'netflix',
    'facebook', 'instagram', 'chase', 'wellsfargo', 'bankofamerica', 'irs',
    'github', 'linkedin', 'coinbase', 'binance'];
  var SHORTENERS = ['bit.ly', 'tinyurl.com', 't.co', 'goo.gl', 'ow.ly',
    'is.gd', 'buff.ly', 'rebrand.ly', 'cutt.ly', 'shorturl.at'];
  var RISKY_TLDS = ['xyz', 'top', 'click', 'zip', 'mov', 'gq', 'tk', 'ml',
    'cf', 'work', 'rest', 'quest', 'sbs', 'cfd'];
  var EXEC_EXT = ['exe', 'msi', 'dmg', 'pkg', 'bat', 'cmd', 'scr', 'jar',
    'apk', 'ps1', 'vbs', 'js', 'hta', 'com', 'pif'];

  function registrable(host) {
    var parts = host.split('.');
    return parts.length <= 2 ? host : parts.slice(-2).join('.');
  }
  function isTrusted(host) {
    var reg = registrable(host);
    return TRUSTED.indexOf(reg) !== -1 || TRUSTED.indexOf(host) !== -1;
  }
  function levenshtein(a, b) {
    var m = a.length, n = b.length, d = [], i, j;
    for (i = 0; i <= m; i++) d.push([i]);
    for (j = 0; j <= n; j++) d[0][j] = j;
    for (i = 1; i <= m; i++) for (j = 1; j <= n; j++) {
      d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1,
        d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
    }
    return d[m][n];
  }

  function assessUrl(raw) {
    var reasons = [], score = 0;
    var input = String(raw || '').trim();
    if (!input) return { level: 'warn', score: 0, host: '', reasons: ['Enter a URL to assess.'] };

    var schemeMatch = input.match(/^([a-zA-Z][a-zA-Z0-9+.-]*):/);
    var scheme = schemeMatch ? schemeMatch[1].toLowerCase() : '';
    if (['javascript', 'vbscript', 'data', 'file', 'blob'].indexOf(scheme) !== -1) {
      return { level: 'block', score: 100, host: scheme + ': link',
        reasons: ['Dangerous scheme "' + scheme + ':" can run code or hide its destination. Never open it from a message or AI answer.'] };
    }
    var candidate = scheme ? input : 'https://' + input;
    var url;
    try { url = new URL(candidate); } catch (e) {
      return { level: 'warn', score: 40, host: '', reasons: ['That does not parse as a valid URL, which is itself a reason to be careful.'] };
    }
    var host = url.hostname.toLowerCase();
    var reg = registrable(host);
    var trusted = isTrusted(host);
    var path = (url.pathname || '').toLowerCase();

    if (url.username || url.password) {
      score += 70;
      reasons.push('Userinfo trick: everything before the "@" is decoration. This link really goes to ' + host + ', not to the brand named before the "@".');
    }
    if (/^\d{1,3}(\.\d{1,3}){3}$/.test(host) || host.indexOf(':') !== -1) {
      score += 45;
      reasons.push('The destination is a raw IP address, not a named site. Legitimate login and payment pages almost never do this.');
    }
    if (host.indexOf('xn--') !== -1) {
      score += 40;
      reasons.push('Punycode host (' + host + '): the displayed name may imitate a brand with lookalike Unicode characters.');
    }
    if (!trusted) {
      var labels = host.split('.');
      var core = labels.length >= 2 ? labels[labels.length - 2] : host;
      var coreSquashed = core.replace(/[^a-z0-9]/g, '');
      var hostSquashed = host.replace(/[^a-z0-9]/g, '')
        .replace(/0/g, 'o').replace(/1/g, 'l').replace(/3/g, 'e')
        .replace(/5/g, 's').replace(/\$/g, 's');
      BRANDS.forEach(function (brand) {
        var inLabel = labels.some(function (label) {
          var squashedLabel = label.replace(/[^a-z0-9]/g, '')
            .replace(/0/g, 'o').replace(/1/g, 'l').replace(/3/g, 'e')
            .replace(/5/g, 's').replace(/\$/g, 's');
          if (brand.length >= 5) return squashedLabel.indexOf(brand) !== -1;
          return label.split('-').indexOf(brand) !== -1;
        });
        if (inLabel && reg.replace(/[^a-z0-9]/g, '').indexOf(brand) === -1) {
          score += 65;
          reasons.push('Brand impersonation: the domain imitates "' + brand + '" but is really ' + host + '.');
        } else if (inLabel && coreSquashed !== brand) {
          score += 65;
          reasons.push('Brand impersonation: the domain imitates "' + brand + '" but is really ' + host + '.');
        } else if (coreSquashed !== brand && coreSquashed.length >= 5 &&
                   levenshtein(coreSquashed, brand) === 1) {
          score += 60;
          reasons.push('Lookalike domain: "' + core + '" is one character away from "' + brand + '", a classic phishing pattern.');
        }
      });
      if (/(secure|verify|login|signin|account|update|confirm|wallet|support)/.test(hostSquashed) &&
          /(login|verify|secure|account|password|signin|confirm)/.test(path + hostSquashed)) {
        score += 25;
        reasons.push('Credential-harvesting shape: security and login language in the domain and path of an unfamiliar site.');
      }
      var tld = labels[labels.length - 1];
      if (RISKY_TLDS.indexOf(tld) !== -1) {
        score += 15;
        reasons.push('The ".' + tld + '" domain ending is frequently abused for disposable phishing sites (a weak signal on its own).');
      }
      if (labels.length >= 5) {
        score += 15;
        reasons.push('Excessive subdomains (' + labels.length + ' levels) are often used to push the real domain out of sight.');
      }
      if ((core.match(/-/g) || []).length >= 3) {
        score += 10;
        reasons.push('Many hyphens in the domain, common in throwaway impersonation sites.');
      }
    }
    if (SHORTENERS.indexOf(reg) !== -1) {
      score += 35;
      reasons.push('URL shortener: the real destination is hidden until after the click. ComplyMesh warns rather than blocks on this alone.');
    }
    var extMatch = path.match(/\.([a-z0-9]{2,4})$/);
    if (extMatch && EXEC_EXT.indexOf(extMatch[1]) !== -1) {
      score += 50;
      reasons.push('Executable download (.' + extMatch[1] + '): opening this would download a program, not a web page.');
    }
    if (/\.[a-z0-9]{2,4}\.(exe|scr|bat|cmd|js|vbs|hta)$/.test(path)) {
      score += 30;
      reasons.push('Double extension, a classic way to disguise an executable as a document.');
    }
    if (url.protocol === 'http:' && /(login|signin|password|pay|checkout|account)/.test(path + host)) {
      score += 35;
      reasons.push('Plain HTTP on a login or payment-looking page: anything typed there travels unencrypted.');
    }
    if (url.port && ['80', '443'].indexOf(url.port) === -1) {
      score += 15;
      reasons.push('Nonstandard port ' + url.port + ', unusual for a public login or payment site.');
    }
    if (/%25[0-9a-f]{2}/i.test(input) || (input.match(/%[0-9a-f]{2}/gi) || []).length >= 6) {
      score += 15;
      reasons.push('Heavily encoded URL, which can hide the real destination from a quick read.');
    }

    var level = score >= 60 ? 'block' : (score >= 30 ? 'warn' : 'allow');
    if (level === 'allow' && reasons.length === 0) {
      reasons.push(trusted
        ? host + ' is the genuine domain, and nothing about this link looks deceptive.'
        : 'No strong deception signals found. That is not a guarantee; stay alert if the page asks for credentials.');
    }
    return { level: level, score: score, host: host, reasons: reasons };
  }

  function scanPrompt(text) {
    var findings = [];
    var t = String(text || '');
    if (/\b\d{3}-\d{2}-\d{4}\b/.test(t)) findings.push({ level: 'block', label: 'Social Security number pattern', action: 'Blocked: SSNs never go to an external AI service under the sample policy.' });
    if (/\b(?:\d[ -]?){15}\d\b/.test(t)) findings.push({ level: 'block', label: 'Payment card number pattern', action: 'Blocked: card numbers are stopped before the provider sees them.' });
    if (/\b(sk-[A-Za-z0-9_-]{16,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,})\b/.test(t)) findings.push({ level: 'block', label: 'API key / credential pattern', action: 'Blocked: credentials in prompts are treated as a leak in progress.' });
    if (/[\w.+-]+@[\w-]+\.[\w.]+/.test(t)) findings.push({ level: 'warn', label: 'Email address', action: 'Warned or redacted: personal identifiers are flagged for the user to confirm.' });
    if (/\b(password|passwd|pwd)\s*[:=]/i.test(t)) findings.push({ level: 'block', label: 'Password assignment', action: 'Blocked: passwords must never be pasted into AI tools.' });
    return findings;
  }

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { assessUrl: assessUrl, scanPrompt: scanPrompt };
  }
  if (typeof document === 'undefined') return;

  document.documentElement.classList.add('js');
  var year = document.getElementById('year');
  if (year) year.textContent = String(new Date().getFullYear());

  /* Mobile nav */
  var toggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('site-nav');
  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    nav.addEventListener('click', function (e) {
      if (e.target.tagName === 'A') {
        nav.classList.remove('open');
        toggle.setAttribute('aria-expanded', 'false');
      }
    });
  }

  /* Scroll reveal, respecting reduced motion */
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var revealEls = document.querySelectorAll('.reveal');
  if (reduced || !('IntersectionObserver' in window)) {
    revealEls.forEach(function (el) { el.classList.add('in'); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('in');
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12 });
    revealEls.forEach(function (el) { io.observe(el); });
  }

  function renderVerdict(box, level, title, host, reasons, note) {
    box.className = 'verdict verdict-' + level;
    box.textContent = '';
    var head = document.createElement('div');
    head.className = 'verdict-head';
    var badge = document.createElement('span');
    badge.className = 'verdict-badge verdict-badge-' + level;
    badge.textContent = level === 'allow' ? 'Allow' : (level === 'warn' ? 'Warn' : 'Block');
    head.appendChild(badge);
    var titleEl = document.createElement('span');
    titleEl.textContent = title;
    head.appendChild(titleEl);
    box.appendChild(head);
    if (host) {
      var hostEl = document.createElement('p');
      hostEl.className = 'verdict-host';
      hostEl.textContent = 'Real destination: ' + host;
      box.appendChild(hostEl);
    }
    var list = document.createElement('ul');
    reasons.forEach(function (r) {
      var li = document.createElement('li');
      li.textContent = r;
      list.appendChild(li);
    });
    box.appendChild(list);
    if (note) {
      var noteEl = document.createElement('p');
      noteEl.className = 'verdict-note';
      noteEl.textContent = note;
      box.appendChild(noteEl);
    }
  }

  /* Link checker demo */
  var urlInput = document.getElementById('url-input');
  var urlBox = document.getElementById('url-verdict');
  var presets = document.querySelectorAll('.preset');
  function checkUrl(value) {
    var result = assessUrl(value);
    var title = result.level === 'block'
      ? 'ComplyMesh would stop this click and inform the user.'
      : result.level === 'warn'
        ? 'ComplyMesh would warn before opening this.'
        : 'ComplyMesh would let this open.';
    var note = result.level === 'block'
      ? 'The user could still force it with "Proceed anyway", a deliberate second action written to the audit log.'
      : 'Computed locally in your browser. The link was not opened and nothing was sent anywhere.';
    renderVerdict(urlBox, result.level, title, result.host, result.reasons, note);
  }
  presets.forEach(function (btn) {
    btn.setAttribute('aria-pressed', 'false');
    btn.addEventListener('click', function () {
      presets.forEach(function (b) { b.setAttribute('aria-pressed', 'false'); });
      btn.setAttribute('aria-pressed', 'true');
      urlInput.value = btn.getAttribute('data-url');
      checkUrl(urlInput.value);
    });
  });
  var urlBtn = document.getElementById('url-check');
  if (urlBtn) urlBtn.addEventListener('click', function () { checkUrl(urlInput.value); });
  if (urlInput) urlInput.addEventListener('keydown', function (e) {
    if (e.key === 'Enter') { e.preventDefault(); checkUrl(urlInput.value); }
  });

  /* Prompt scan demo */
  var promptInput = document.getElementById('prompt-input');
  var promptBox = document.getElementById('prompt-verdict');
  var promptBtn = document.getElementById('prompt-check');
  if (promptBtn) promptBtn.addEventListener('click', function () {
    var findings = scanPrompt(promptInput.value);
    if (!findings.length) {
      renderVerdict(promptBox, 'allow', 'Nothing sensitive detected in this synthetic prompt.', '',
        ['No SSN, card, credential, password, or email patterns found.'],
        'A simplified demo of the scanner. Real policies add categories, custom rules, and per-service actions.');
      return;
    }
    var worst = findings.some(function (f) { return f.level === 'block'; }) ? 'block' : 'warn';
    renderVerdict(promptBox, worst,
      worst === 'block' ? 'This prompt would be stopped before it left.' : 'This prompt would warn or redact first.',
      '',
      findings.map(function (f) { return f.label + ' — ' + f.action; }),
      'Scanned locally in your browser. Nothing was sent anywhere.');
  });
})();
