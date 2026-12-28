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

  var PACKS = {
    base: { name: 'Base policy', rules: ['SSN block', 'Card block', 'Credential block', 'Email warn'] },
    us: { name: 'United States · HIPAA', rules: ['Health data redact', 'MRN block', 'PHI terms redact', 'SSN block', 'Credential block'] },
    eu: { name: 'European Union · EU AI Act', rules: ['Biometric block', 'Employment screening warn', 'Personal data warn', 'Credential block'] },
    in: { name: 'India · Financial services', rules: ['Financial data redact', 'IBAN block', 'Bank account block', 'CVV block', 'Card block'] }
  };

  function scanPrompt(text, pack) {
    var findings = [];
    var t = String(text || '');
    var active = PACKS[pack] ? pack : 'base';
    if (/\b\d{3}-\d{2}-\d{4}\b/.test(t)) findings.push({ level: 'block', label: 'Social Security number pattern', action: 'Blocked: SSNs never go to an external AI service under the sample policy.' });
    if (/\b(?:\d[ -]?){15}\d\b/.test(t)) findings.push({ level: 'block', label: 'Payment card number pattern', action: 'Blocked: card numbers are stopped before the provider sees them.' });
    if (/\b(sk-[A-Za-z0-9_-]{16,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,})\b/.test(t)) findings.push({ level: 'block', label: 'API key / credential pattern', action: 'Blocked: credentials in prompts are treated as a leak in progress.' });
    if (/\b(password|passwd|pwd)\s*[:=]/i.test(t)) findings.push({ level: 'block', label: 'Password assignment', action: 'Blocked: passwords must never be pasted into AI tools.' });

    if (active === 'us') {
      if (/\bMRN\s*[:#]?\s*[A-Z0-9-]{4,}\b/i.test(t)) findings.push({ level: 'block', label: 'HIPAA · Medical record number', action: 'Blocked by the US HIPAA pack: MRN is in block_subs.' });
      if (/\b(patient|diagnosis|treatment plan|discharge summary|lab results?)\b/i.test(t)) findings.push({ level: 'warn', label: 'HIPAA · PHI terms', action: 'Redacted by the US HIPAA pack: health content is never forwarded in the clear.' });
    }
    if (active === 'eu') {
      if (/\b(facial recognition|fingerprint|voiceprint|iris scan|biometric)\b/i.test(t)) findings.push({ level: 'block', label: 'EU AI Act · Biometric identification', action: 'Blocked by the EU pack: biometric identification content is a hard stop.' });
      if (/\b(candidate screening|resume screening|employee monitoring|performance scoring)\b/i.test(t)) findings.push({ level: 'warn', label: 'EU AI Act · Employment screening', action: 'Warned by the EU pack: high-risk workplace AI use needs review.' });
    }
    if (active === 'in') {
      if (/\b[A-Z]{2}\d{2}(?:[A-Z0-9]{11,30}|(?:[ ]?[A-Z0-9]{4}){3,7})\b/.test(t)) findings.push({ level: 'block', label: 'India financial · IBAN', action: 'Blocked by the India financial pack: account identifiers do not leave.' });
      if (/\b(bank account|account number|a\/c)\s*[:#]?\s*\d{6,}\b/i.test(t)) findings.push({ level: 'block', label: 'India financial · Bank account', action: 'Blocked by the India financial pack: bank-account identifiers are in block_subs.' });
      if (/\b(cvv|cvc)\s*[:=]?\s*\d{3,4}\b/i.test(t)) findings.push({ level: 'block', label: 'India financial · CVV', action: 'Blocked by the India financial pack: card security codes never go to a provider.' });
      if (/\b(invoice|payment|transfer|loan|account)\b/i.test(t) && !findings.length) findings.push({ level: 'warn', label: 'India financial · Financial data', action: 'Redacted by the India financial pack before forwarding.' });
    }
    if (/[\w.+-]+@[\w-]+\.[\w.]+/.test(t)) findings.push({ level: 'warn', label: active === 'eu' ? 'EU · Personal data (email)' : 'Email address', action: 'Warned or redacted: personal identifiers are flagged for the user to confirm.' });
    return findings;
  }

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { assessUrl: assessUrl, scanPrompt: scanPrompt, PACKS: PACKS };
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
    /* Reset the menu when the viewport crosses back to desktop nav */
    var desktopNav = window.matchMedia('(min-width: 1181px)');
    var closeOnDesktop = function (e) {
      if (e.matches) {
        nav.classList.remove('open');
        toggle.setAttribute('aria-expanded', 'false');
      }
    };
    if (desktopNav.addEventListener) desktopNav.addEventListener('change', closeOnDesktop);
    else if (desktopNav.addListener) desktopNav.addListener(closeOnDesktop);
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

  function renderVerdict(box, level, title, host, reasons, note, score, audit) {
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
    if (typeof score === 'number') {
      var meter = document.createElement('div');
      meter.className = 'risk-meter';
      var meterHead = document.createElement('div');
      meterHead.className = 'risk-meter-head';
      var meterLabel = document.createElement('span');
      meterLabel.textContent = 'Risk score';
      var meterValue = document.createElement('span');
      meterValue.textContent = Math.min(100, Math.max(0, score)) + ' / 100';
      meterHead.appendChild(meterLabel);
      meterHead.appendChild(meterValue);
      var track = document.createElement('div');
      track.className = 'risk-track';
      var fill = document.createElement('div');
      fill.className = 'risk-fill';
      fill.style.transform = 'scaleX(' + (Math.min(100, Math.max(4, score)) / 100) + ')';
      track.appendChild(fill);
      meter.appendChild(meterHead);
      meter.appendChild(track);
      box.appendChild(meter);
    }
    if (audit) {
      var auditEl = document.createElement('p');
      auditEl.className = 'audit-preview';
      var auditStrong = document.createElement('strong');
      auditStrong.textContent = 'Audit preview · ';
      auditEl.appendChild(auditStrong);
      auditEl.appendChild(document.createTextNode(audit));
      box.appendChild(auditEl);
    }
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
    renderVerdict(urlBox, result.level, title, result.host, result.reasons, note, result.score, 'malicious-link:' + result.level + ' · host=' + (result.host || 'unknown') + ' · query secrets not stored · override=' + (result.level === 'block' ? 'requires explicit Proceed anyway' : 'not needed'));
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

  /* Prompt scan demo with country validation packs */
  var promptInput = document.getElementById('prompt-input');
  var promptBox = document.getElementById('prompt-verdict');
  var promptBtn = document.getElementById('prompt-check');
  var packSelect = document.getElementById('pack-select');
  var enabledRules = document.getElementById('enabled-rules');
  var promptPresets = document.querySelectorAll('.prompt-preset');
  var resetBtn = document.getElementById('demo-reset');
  var PROMPT_EXAMPLES = {
    us: 'Summarize the discharge summary for patient MRN: ABC123456, diagnosis diabetes, email jane.doe@example.com',
    eu: 'Use facial recognition and candidate screening to score applicants, then email jane.doe@example.com',
    'in': 'Transfer the invoice payment from bank account 12345678, IBAN DE89370400440532013000, CVV 123',
    base: 'Summarize the claim for member SSN 123-45-6789, card 4242 4242 4242 4242, email jane.doe@example.com'
  };
  function currentPack() { return packSelect && PACKS[packSelect.value] ? packSelect.value : 'base'; }
  function renderEnabledRules() {
    if (!enabledRules) return;
    enabledRules.textContent = '';
    PACKS[currentPack()].rules.forEach(function (rule) {
      var li = document.createElement('li');
      li.textContent = rule;
      enabledRules.appendChild(li);
    });
  }
  function scanCurrentPrompt() {
    var pack = currentPack();
    var findings = scanPrompt(promptInput.value, pack);
    if (!findings.length) {
      renderVerdict(promptBox, 'allow', 'Nothing sensitive detected under ' + PACKS[pack].name + '.', '',
        ['No enabled validation matched this synthetic prompt.'],
        'A simplified demo of the scanner. Real policies add categories, custom rules, and per-service actions.',
        5,
        'prompt:allow · pack=' + pack + ' · findings=0 · hash-chained');
      return;
    }
    var worst = findings.some(function (f) { return f.level === 'block'; }) ? 'block' : 'warn';
    var score = Math.min(100, findings.reduce(function (sum, f) { return sum + (f.level === 'block' ? 42 : 22); }, 8));
    renderVerdict(promptBox, worst,
      worst === 'block' ? 'This prompt would be stopped before it left.' : 'This prompt would warn or redact first.',
      '',
      findings.map(function (f) { return f.label + ' — ' + f.action; }),
      'Scanned locally in your browser under ' + PACKS[pack].name + '. Nothing was sent anywhere.',
      score,
      'prompt:' + worst + ' · pack=' + pack + ' · findings=' + findings.length + ' · sensitive values not stored · hash-chained');
  }
  if (packSelect) packSelect.addEventListener('change', function () {
    renderEnabledRules();
    if (promptInput) promptInput.value = PROMPT_EXAMPLES[currentPack()];
    scanCurrentPrompt();
  });
  promptPresets.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var pack = btn.getAttribute('data-pack');
      if (packSelect) packSelect.value = pack;
      renderEnabledRules();
      if (promptInput) promptInput.value = PROMPT_EXAMPLES[pack];
      scanCurrentPrompt();
    });
  });
  if (promptBtn) promptBtn.addEventListener('click', scanCurrentPrompt);
  if (resetBtn) resetBtn.addEventListener('click', function () {
    if (packSelect) packSelect.value = 'us';
    renderEnabledRules();
    if (promptInput) promptInput.value = PROMPT_EXAMPLES.us;
    if (promptBox) {
      promptBox.className = 'verdict';
      promptBox.textContent = '';
      var empty = document.createElement('p');
      empty.className = 'verdict-empty';
      empty.textContent = 'Scan the synthetic prompt to see what would be blocked, warned on, or redacted.';
      promptBox.appendChild(empty);
    }
    if (urlInput) urlInput.value = '';
    presets.forEach(function (b) { b.setAttribute('aria-pressed', 'false'); });
    if (urlBox) {
      urlBox.className = 'verdict';
      urlBox.textContent = '';
      var urlEmpty = document.createElement('p');
      urlEmpty.className = 'verdict-empty';
      urlEmpty.textContent = 'Choose an example above to see an allow, warn, or block verdict with reasons.';
      urlBox.appendChild(urlEmpty);
    }
  });
  renderEnabledRules();
})();

/* Feature demo videos: respect reduced motion, pause offscreen. */
(function () {
  'use strict';
  if (typeof document === 'undefined') return;
  var videos = document.querySelectorAll('video[autoplay]');
  if (!videos.length) return;
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    videos.forEach(function (v) { v.removeAttribute('autoplay'); v.pause(); v.controls = true; });
    return;
  }
  if ('IntersectionObserver' in window) {
    var vio = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) { var p = entry.target.play(); if (p && p.catch) p.catch(function () {}); }
        else entry.target.pause();
      });
    }, { threshold: 0.25 });
    videos.forEach(function (v) { vio.observe(v); });
  }
})();
