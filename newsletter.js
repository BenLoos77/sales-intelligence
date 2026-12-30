// Newsletter-Anmeldung, gemeinsam für Startseite und alle Artikel.
// Schickt an https://www.b77.de/api/newsletter (Bot-Schutz und Versand dort),
// nicht mehr direkt an Brevo. Kontakt zu b77.de entsteht erst, wenn jemand ins
// Formular klickt, nicht beim Lesen.
(function () {
  var MINDESTZEIT = 3200, MARKE_GILT = 60 * 60 * 1000;
  var marke = null; // { wert: Promise, seit: Zeit }

  function holen(ziel) {
    if (marke && Date.now() - marke.seit < MARKE_GILT) return marke;
    var neu = { seit: Date.now() };
    neu.wert = fetch(ziel, { cache: 'no-store' }).then(function (r) {
      if (!r.ok) throw new Error('versand');
      return r.json();
    }).then(function (d) { neu.seit = Date.now(); return d.marke; });
    neu.wert.catch(function () { if (marke === neu) marke = null; });
    return (marke = neu);
  }

  var TEXTE = {
    email: 'Bitte prüfen Sie Ihre E-Mail-Adresse.',
    zu_oft: 'Das waren zu viele Versuche. Bitte probieren Sie es in zehn Minuten noch einmal.'
  };
  var AUSWEG = 'Die Anmeldung hat gerade nicht geklappt. Bitte versuchen Sie es später noch einmal oder schreiben Sie an kontakt@b77.de.';

  function melden(form, text) {
    var p = form.nextElementSibling;
    if (!p || p.className !== 'nl-meldung') {
      p = document.createElement('p');
      p.className = 'nl-meldung';
      p.setAttribute('role', 'alert');
      p.style.cssText = 'margin:10px 0;font-size:13px;line-height:1.45;color:inherit';
      form.after(p);
    }
    p.textContent = text;
  }

  function danke(form) {
    var alt = form.nextElementSibling;
    if (alt && alt.className === 'nl-meldung') alt.remove();
    var art = form.getAttribute('data-newsletter');
    if (art === 'haupt') {
      document.getElementById('formFields').style.display = 'none';
      document.getElementById('successMsg').classList.add('show');
    } else if (art === 'fenster') {
      var f = document.getElementById('nlWidget');
      f.classList.add('success');
      setTimeout(function () { f.classList.add('hidden'); }, 9000);
    } else {
      var p = document.createElement('p');
      p.setAttribute('role', 'status');
      p.style.cssText = 'font-family:var(--serif);font-style:italic;padding:8px 14px;margin:0';
      p.textContent = 'Danke! Sie erhalten gleich eine Mail mit dem Bestätigungslink, sofern Ihre Adresse noch nicht angemeldet ist.';
      form.replaceChildren(p);
    }
  }

  function senden(form) {
    var knopf = form.querySelector('button[type="submit"]');
    var m = holen(form.action);
    knopf.disabled = true;
    return m.wert.then(function (wert) {
      var warten = Math.max(0, m.seit + MINDESTZEIT - Date.now());
      return new Promise(function (weiter) { setTimeout(weiter, warten); }).then(function () {
        return fetch(form.action, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ email: form.elements.EMAIL.value, zusatz: form.elements.zusatz.value, marke: wert })
        });
      });
    }).then(function (r) { return r.json(); }).then(function (d) {
      if (d.ok) return danke(form);
      if (d.fehler === 'marke' || d.fehler === 'zu_schnell') marke = null;
      melden(form, TEXTE[d.fehler] || AUSWEG);
    }).catch(function () { melden(form, AUSWEG); }).then(function () { knopf.disabled = false; });
  }

  document.querySelectorAll('form[data-newsletter]').forEach(function (form) {
    form.addEventListener('focusin', function () { holen(form.action); });
    form.addEventListener('submit', function (e) { e.preventDefault(); senden(form); });
  });
  var zu = document.getElementById('nlClose');
  if (zu) zu.addEventListener('click', function () { document.getElementById('nlWidget').classList.add('hidden'); });
})();
