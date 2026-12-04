/* ============================================================================
   game-ui-kit v1.0 — Tier 1: 10 Zero-Dependency Base Game UI Primitives
   <gp-glyph>, <gp-button>, <gp-panel>, <gp-meter>, <gp-currency>,
   <gp-slot>, <gp-tabs>, <gp-tag>, <gp-control>, <gp-toast>
   ============================================================================ */
(function () {
  const GLYPH_MAP = {
    kb:    { confirm: "E", cancel: "ESC", interact: "E", scan: "TAB", ability1: "1", ability2: "2", ability3: "3", ability4: "4" },
    xbox:  { confirm: "A", cancel: "B",   interact: "X", scan: "LB",  ability1: "RB", ability2: "LT", ability3: "RT", ability4: "Y" },
    ps:    { confirm: "×", cancel: "○",   interact: "□", scan: "L1",  ability1: "R1", ability2: "L2", ability3: "R2", ability4: "△" },
    touch: { confirm: "TAP", cancel: "BACK", interact: "TAP", scan: "HOLD", ability1: "A1", ability2: "A2", ability3: "A3", ability4: "A4" },
  };

  window.GameUIKit = window.GameUIKit || {
    inputMode: document.documentElement.dataset.input || "kb",
    setInputMode(mode) {
      if (!GLYPH_MAP[mode]) return;
      this.inputMode = mode;
      document.documentElement.dataset.input = mode;
      document.dispatchEvent(new CustomEvent("gp-input-change", { detail: { mode } }));
    },
  };

  /* 1. <gp-glyph> */
  class GPGlyph extends HTMLElement {
    static get observedAttributes() { return ["action"]; }
    connectedCallback() {
      this._onInput = () => this.render();
      document.addEventListener("gp-input-change", this._onInput);
      this.render();
    }
    disconnectedCallback() { document.removeEventListener("gp-input-change", this._onInput); }
    attributeChangedCallback() { this.render(); }
    render() {
      const mode = window.GameUIKit.inputMode || "kb";
      const act = this.getAttribute("action") || "confirm";
      const txt = (GLYPH_MAP[mode] && GLYPH_MAP[mode][act]) || act.toUpperCase();
      this.innerHTML = `<span class="gp-glyph ${mode}" aria-hidden="true">${txt}</span>`;
    }
  }
  if (!customElements.get("gp-glyph")) customElements.define("gp-glyph", GPGlyph);

  /* 2. <gp-button> */
  class GPButton extends HTMLElement {
    static get observedAttributes() { return ["variant", "action", "disabled", "label"]; }
    connectedCallback() {
      if (!this._label) this._label = this.getAttribute("label") || this.textContent.trim();
      this.render();
    }
    attributeChangedCallback(name, _o, val) {
      if (name === "label" && val !== null) this._label = val;
      if (this.isConnected) this.render();
    }
    render() {
      const variant = this.getAttribute("variant") || "secondary";
      const action = this.getAttribute("action");
      const disabled = this.hasAttribute("disabled");
      const busyMs = Number(this.getAttribute("busy-ms") || 260);
      const label = this.getAttribute("label") || this._label || "ACTION";
      const glyph = action ? `<gp-glyph action="${action}"></gp-glyph>` : "";
      this.innerHTML = `<button class="gp-btn ${variant}" type="button" ${disabled ? "disabled" : ""}>${glyph}<span class="gp-btn-lbl">${label}</span></button>`;
      const btn = this.querySelector("button");
      btn.addEventListener("click", (e) => {
        if (this._locked) { e.stopImmediatePropagation(); return; }
        this._locked = true;
        btn.setAttribute("aria-busy", "true");
        setTimeout(() => { this._locked = false; btn.removeAttribute("aria-busy"); }, busyMs);
        this.dispatchEvent(new CustomEvent("gp-click", { bubbles: true }));
      });
    }
  }
  if (!customElements.get("gp-button")) customElements.define("gp-button", GPButton);

  /* 3. <gp-panel> */
  class GPPanel extends HTMLElement {
    connectedCallback() {
      if (this._mounted) return;
      this._mounted = true;
      const bodyNodes = Array.from(this.childNodes);
      const tone = this.getAttribute("tone") || "default";
      const title = this.getAttribute("title") || "";
      const sub = this.getAttribute("subtitle") || "";
      const wrap = document.createElement("section");
      wrap.className = `gp-panel ${tone}`;
      if (title || sub) {
        const hd = document.createElement("div");
        hd.className = "gp-panel-head";
        hd.innerHTML = `<span class="gp-panel-title">${title}</span><span class="gp-panel-sub">${sub}</span>`;
        wrap.appendChild(hd);
      }
      const body = document.createElement("div");
      body.className = "gp-panel-body";
      bodyNodes.forEach((n) => body.appendChild(n));
      wrap.appendChild(body);
      this.appendChild(wrap);
    }
  }
  if (!customElements.get("gp-panel")) customElements.define("gp-panel", GPPanel);

  /* 4. <gp-meter> */
  class GPMeter extends HTMLElement {
    static get observedAttributes() { return ["label", "value", "max", "variant", "segments", "warn-at"]; }
    connectedCallback() { this.render(); }
    attributeChangedCallback() { if (this.isConnected) this.render(); }
    render() {
      const label = this.getAttribute("label") || "HP";
      const val = Number(this.getAttribute("value") || 0);
      const max = Math.max(1, Number(this.getAttribute("max") || 100));
      const variant = this.getAttribute("variant") || "hp";
      const segs = Number(this.getAttribute("segments") || 0);
      const warnAt = Number(this.getAttribute("warn-at") || 999);
      const pct = Math.max(0, Math.min(100, (val / max) * 100));
      const isWarn = pct >= warnAt;

      if (variant === "vertical") {
        this.innerHTML = `
          <div class="gp-meter vertical ${isWarn ? "warn" : ""}">
            <span class="gp-meter-val gp-num">${val}</span>
            <div class="gp-meter-track">
              <div class="gp-meter-overclock" aria-hidden="true"></div>
              <div class="gp-meter-fill" style="height:${pct}%"></div>
            </div>
            <span class="gp-meter-head">${label}</span>
          </div>`;
        return;
      }

      const readout = `${val.toLocaleString()} / ${max.toLocaleString()}`;
      if (segs > 0) {
        const lit = Math.round((val / max) * segs);
        let cells = "";
        for (let i = 0; i < segs; i++) cells += `<span class="gp-meter-seg ${i < lit ? "lit" : ""}"></span>`;
        this.innerHTML = `
          <div class="gp-meter ${variant}">
            <div class="gp-meter-head"><span>${label}</span><span class="gp-meter-val gp-num">${readout}</span></div>
            <div class="gp-meter-segs" style="grid-template-columns:repeat(${segs},1fr)" aria-hidden="true">${cells}</div>
          </div>`;
        return;
      }

      this.innerHTML = `
        <div class="gp-meter ${variant} ${isWarn ? "warn" : ""}">
          <div class="gp-meter-head"><span>${label}</span><span class="gp-meter-val gp-num">${readout}</span></div>
          <div class="gp-meter-track"><div class="gp-meter-fill" style="width:${pct}%"></div></div>
        </div>`;
    }
  }
  if (!customElements.get("gp-meter")) customElements.define("gp-meter", GPMeter);

  /* 5. <gp-currency> */
  class GPCurrency extends HTMLElement {
    static get observedAttributes() { return ["label", "symbol", "value", "tone"]; }
    connectedCallback() { this.render(); }
    attributeChangedCallback() { if (this.isConnected) this.render(); }
    add(delta) {
      const cur = Number(this.getAttribute("value") || 0);
      this.setAttribute("value", String(Math.max(0, cur + delta)));
      const box = this.querySelector(".gp-currency");
      if (box) {
        const pop = document.createElement("span");
        pop.className = "gp-curr-delta";
        pop.textContent = (delta >= 0 ? "+" : "") + delta.toLocaleString();
        box.appendChild(pop);
        setTimeout(() => pop.remove(), 760);
      }
    }
    render() {
      const label = this.getAttribute("label") || "CREDITS";
      const sym = this.getAttribute("symbol") || "€§";
      const val = Number(this.getAttribute("value") || 0);
      const tone = this.getAttribute("tone") || "primary";
      this.innerHTML = `
        <div class="gp-currency ${tone}">
          <span class="gp-curr-lbl">${label}</span>
          <span class="gp-curr-val gp-num">${sym} ${val.toLocaleString()}</span>
        </div>`;
    }
  }
  if (!customElements.get("gp-currency")) customElements.define("gp-currency", GPCurrency);

  /* 6. <gp-slot> */
  class GPSlot extends HTMLElement {
    static get observedAttributes() { return ["name", "slot-label", "tier", "stat", "count", "cooldown", "selected", "equipped", "locked", "icon"]; }
    connectedCallback() { this.render(); }
    attributeChangedCallback() { if (this.isConnected) this.render(); }
    render() {
      const name = this.getAttribute("name") || "Empty Slot";
      const loc = this.getAttribute("slot-label") || "SLOT";
      const tier = Math.max(1, Math.min(5, Number(this.getAttribute("tier") || 3)));
      const stat = this.getAttribute("stat") || "";
      const count = this.getAttribute("count") || "";
      const cd = Math.max(0, Math.min(100, Number(this.getAttribute("cooldown") || 0)));
      const selected = this.hasAttribute("selected");
      const equipped = this.hasAttribute("equipped");
      const locked = this.hasAttribute("locked");
      const icon = this.getAttribute("icon") || "";
      const badge = locked ? "LOCKED" : equipped ? "EQUIPPED" : count ? `x${count}` : `T${tier}`;
      const art = icon ? `<img src="${icon}" alt="${name}">` : `<span>${loc.slice(0, 2)}</span>`;

      this.innerHTML = `
        <button class="gp-slot-btn ${selected ? "selected" : ""}" type="button" style="--slot-tier-color:var(--gp-tier${tier})" ${locked ? "disabled" : ""}>
          <span class="gp-slot-icon">${art}${cd > 0 ? `<span class="gp-slot-cd" style="height:${cd}%"></span>` : ""}</span>
          <span class="gp-slot-meta">
            <span class="gp-slot-loc">${loc}</span>
            <span class="gp-slot-name">${name}</span>
            <span class="gp-slot-stat gp-num">${stat}</span>
          </span>
          <span class="gp-slot-badge gp-num">${badge}</span>
        </button>`;
      this.querySelector("button").addEventListener("click", () => {
        this.dispatchEvent(new CustomEvent("gp-select", { bubbles: true, detail: { name, tier } }));
      });
    }
  }
  if (!customElements.get("gp-slot")) customElements.define("gp-slot", GPSlot);

  /* 7. <gp-tabs> */
  class GPTabs extends HTMLElement {
    static get observedAttributes() { return ["items", "active", "orientation"]; }
    connectedCallback() { this.render(); }
    attributeChangedCallback() { if (this.isConnected) this.render(); }
    render() {
      let items = [];
      try { items = JSON.parse(this.getAttribute("items") || "[]"); } catch { items = []; }
      const active = this.getAttribute("active") || (items[0] && items[0].id) || "";
      const orient = this.getAttribute("orientation") || "horizontal";
      this.innerHTML = `<div class="gp-tabs ${orient}" role="tablist">${items.map((it) => `
        <button class="gp-tab-btn ${it.id === active ? "active" : ""}" type="button" role="tab" aria-selected="${it.id === active}" data-tab-id="${it.id}">
          ${it.action ? `<gp-glyph action="${it.action}"></gp-glyph>` : ""}
          <span>${it.label}</span>
        </button>`).join("")}</div>`;
      this.querySelectorAll("button").forEach((b) => {
        b.addEventListener("click", () => {
          const id = b.dataset.tabId;
          this.setAttribute("active", id);
          this.dispatchEvent(new CustomEvent("gp-tab-change", { bubbles: true, detail: { id } }));
        });
      });
    }
  }
  if (!customElements.get("gp-tabs")) customElements.define("gp-tabs", GPTabs);

  /* 8. <gp-tag> */
  class GPTag extends HTMLElement {
    static get observedAttributes() { return ["tone", "label"]; }
    connectedCallback() {
      if (!this._txt) this._txt = this.getAttribute("label") || this.textContent.trim();
      this.render();
    }
    attributeChangedCallback() { if (this.isConnected) this.render(); }
    render() {
      const tone = this.getAttribute("tone") || "tier3";
      const txt = this.getAttribute("label") || this._txt || "";
      this.innerHTML = `<span class="gp-tag ${tone}">${txt}</span>`;
    }
  }
  if (!customElements.get("gp-tag")) customElements.define("gp-tag", GPTag);

  /* 9. <gp-control> */
  class GPControl extends HTMLElement {
    static get observedAttributes() { return ["type", "label", "value", "options", "min", "max"]; }
    connectedCallback() { this.render(); }
    attributeChangedCallback() { if (this.isConnected) this.render(); }
    render() {
      const type = this.getAttribute("type") || "toggle";
      const label = this.getAttribute("label") || "SETTING";
      const val = this.getAttribute("value") || "";
      if (type === "toggle") {
        const isOn = val === "true" || val === "on" || val === "1";
        this.innerHTML = `<div class="gp-ctrl"><span class="gp-ctrl-lbl">${label}</span><button class="gp-ctrl-btn ${isOn ? "on" : ""}" type="button" aria-pressed="${isOn}">${isOn ? "ON" : "OFF"}</button></div>`;
        this.querySelector("button").addEventListener("click", () => {
          const next = !isOn;
          this.setAttribute("value", next ? "on" : "off");
          this.dispatchEvent(new CustomEvent("gp-change", { bubbles: true, detail: { value: next } }));
        });
      } else if (type === "slider") {
        const min = Number(this.getAttribute("min") || 0);
        const max = Number(this.getAttribute("max") || 100);
        const num = Number(val || 75);
        this.innerHTML = `<div class="gp-ctrl"><span class="gp-ctrl-lbl">${label}</span><span class="gp-ctrl-right"><input class="gp-range" type="range" min="${min}" max="${max}" value="${num}" aria-label="${label}"><span class="gp-ctrl-val gp-num">${num}%</span></span></div>`;
        const inp = this.querySelector("input");
        inp.addEventListener("input", () => {
          this.querySelector(".gp-ctrl-val").textContent = inp.value + "%";
          this.dispatchEvent(new CustomEvent("gp-change", { bubbles: true, detail: { value: Number(inp.value) } }));
        });
      } else {
        const opts = (this.getAttribute("options") || "LOW,MED,HIGH,ULTRA").split(",").map((s) => s.trim());
        let idx = Math.max(0, opts.indexOf(val));
        this.innerHTML = `<div class="gp-ctrl"><span class="gp-ctrl-lbl">${label}</span><span class="gp-ctrl-right"><button class="gp-ctrl-btn" data-dir="-1" type="button" aria-label="Previous">&lt;</button><span class="gp-ctrl-val gp-num">${opts[idx]}</span><button class="gp-ctrl-btn" data-dir="1" type="button" aria-label="Next">&gt;</button></span></div>`;
        this.querySelectorAll("button").forEach((b) => {
          b.addEventListener("click", () => {
            idx = (idx + Number(b.dataset.dir) + opts.length) % opts.length;
            this.setAttribute("value", opts[idx]);
            this.dispatchEvent(new CustomEvent("gp-change", { bubbles: true, detail: { value: opts[idx] } }));
          });
        });
      }
    }
  }
  if (!customElements.get("gp-control")) customElements.define("gp-control", GPControl);

  /* 10. <gp-toast> */
  class GPToast extends HTMLElement {
    connectedCallback() {
      this.innerHTML = `<div class="gp-toast" role="status" aria-live="polite"></div>`;
      const el = this.querySelector(".gp-toast");
      let timer = null;
      window.GameToast = {
        show(msg, tone = "primary") {
          el.textContent = msg;
          el.className = `gp-toast ${tone} show`;
          clearTimeout(timer);
          timer = setTimeout(() => el.classList.remove("show"), 2200);
        },
      };
    }
  }
  if (!customElements.get("gp-toast")) customElements.define("gp-toast", GPToast);
})();
