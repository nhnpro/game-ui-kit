/* ============================================================================
   game-ui-kit v1.0 — Tier 2: Advanced Gameplay Organisms
   Composed strictly from Tier 1 Base Primitives & --gp-* tokens.
   ============================================================================ */
(function () {
  /* @ORGANISM:stat-inspector */
  class GPStatInspector extends HTMLElement {
    connectedCallback() { this.render(); }
    render() {
      const title = this.getAttribute("title") || "KIROSHI 'COCKATRICE'";
      const tier = this.getAttribute("tier") || "tier5";
      const tierText = this.getAttribute("tier-label") || "TIER 5 ICONIC";
      const desc = this.getAttribute("desc") || "Thermal weakpoint lock + critical overdrive optics.";
      const cta = this.getAttribute("cta-label") || "INSTALL CHROME — €§ 420";
      let deltas = [];
      try { deltas = JSON.parse(this.getAttribute("deltas") || "[]"); } catch { deltas = []; }
      if (!deltas.length) {
        deltas = [
          { k: "ARMOR", v: "295", d: "+10" },
          { k: "DMG", v: "62", d: "+8" },
          { k: "CRIT", v: "40%", d: "+16%" },
          { k: "CAP", v: "146", d: "-12", down: true },
        ];
      }
      this.innerHTML = `
        <gp-panel title="${title}" subtitle="INSPECTOR">
          <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:6px">
            <span style="font-size:12.5px;color:var(--gp-ink-muted)">${desc}</span>
            <gp-tag tone="${tier}" label="${tierText}"></gp-tag>
          </div>
          <div class="gp-deltas">
            ${deltas.map((s) => `
              <div class="gp-delta-cell">
                <span class="gp-delta-k">${s.k}</span>
                <span class="gp-delta-v gp-num">${s.v}</span>
                <span class="gp-delta-d gp-num ${s.down ? "down" : ""}">${s.d}</span>
              </div>`).join("")}
          </div>
          <gp-button variant="primary" action="confirm" block label="${cta}"></gp-button>
        </gp-panel>`;
      this.querySelector("gp-button").addEventListener("gp-click", () => {
        if (window.GameToast) window.GameToast.show(`INSTALLED // ${title}`);
        this.dispatchEvent(new CustomEvent("gp-install", { bubbles: true, detail: { title } }));
      });
    }
  }
  if (!customElements.get("gp-stat-inspector")) customElements.define("gp-stat-inspector", GPStatInspector);
  /* @END:stat-inspector */

  /* @ORGANISM:dialogue-stack */
  class GPDialogueStack extends HTMLElement {
    connectedCallback() { this.render(); }
    render() {
      const speaker = this.getAttribute("speaker") || "VEX // KABUKI FIXER";
      const line = this.getAttribute("line") || "Militech locked down the Arasaka deck. Pick your play, Kairo.";
      let choices = [];
      try { choices = JSON.parse(this.getAttribute("choices") || "[]"); } catch { choices = []; }
      if (!choices.length) {
        choices = [
          { label: "Spoof their ICE transponder through Access Point 09", tag: "INT 7/7", tone: "check-ok", story: true },
          { label: "What kind of chrome is the Enforcer squad packing?", tag: "INTEL", tone: "tier3", story: false },
          { label: "Force the armored bulkhead open yourself", tag: "BODY 4/6", tone: "check-locked", locked: true },
        ];
      }
      this.innerHTML = `
        <div class="gp-dlg-wrap">
          <div class="gp-dlg-sub">
            <div class="gp-dlg-spk">${speaker}</div>
            <div class="gp-dlg-line">${line}</div>
          </div>
          ${choices.map((c, idx) => `
            <button class="gp-dlg-btn ${c.story ? "story" : ""}" type="button" data-idx="${idx}" ${c.locked ? "disabled" : ""}>
              <span>${c.label}</span>
              <gp-tag tone="${c.tone || "tier3"}" label="${c.tag}"></gp-tag>
            </button>`).join("")}
        </div>`;
      this.querySelectorAll(".gp-dlg-btn").forEach((b) => {
        b.addEventListener("click", () => {
          const ch = choices[Number(b.dataset.idx)];
          if (!ch.story) b.classList.add("asked");
          if (window.GameToast) window.GameToast.show(`DIALOGUE // ${ch.tag}`);
          this.dispatchEvent(new CustomEvent("gp-choice", { bubbles: true, detail: ch }));
        });
      });
    }
  }
  if (!customElements.get("gp-dialogue-stack")) customElements.define("gp-dialogue-stack", GPDialogueStack);
  /* @END:dialogue-stack */

  /* @ORGANISM:holocall */
  class GPHolocall extends HTMLElement {
    connectedCallback() { this.render(); }
    render() {
      const speaker = this.getAttribute("speaker") || "VEX";
      const role = this.getAttribute("role") || "KABUKI FIXER";
      const initials = speaker.slice(0, 2).toUpperCase();
      this.innerHTML = `
        <aside class="gp-holo" aria-label="Holocall ${speaker}">
          <div class="gp-holo-top">
            <span>HOLOCALL</span>
            <span class="gp-holo-eq" aria-hidden="true"><span></span><span></span><span></span><span></span></span>
          </div>
          <div class="gp-holo-body">
            <div class="gp-holo-avatar">${initials}</div>
          </div>
          <div class="gp-holo-foot">
            <span class="gp-holo-name">${speaker}</span>
            <span class="gp-holo-role">${role}</span>
          </div>
        </aside>`;
    }
  }
  if (!customElements.get("gp-holocall")) customElements.define("gp-holocall", GPHolocall);
  /* @END:holocall */

  /* @ORGANISM:quickhack-scanner */
  class GPQuickhackScanner extends HTMLElement {
    connectedCallback() { this.render(); }
    render() {
      const target = this.getAttribute("target") || "MILITECH ENFORCER";
      const hacks = [
        { name: "SHORT CIRCUIT", ram: "2 RAM · 1.2s", desc: "High-voltage EMP shock (+40% vs Armored)" },
        { name: "CYBERWARE MALFUNCTION", ram: "3 RAM · 1.5s", desc: "Jams enemy weapons & strips armor" },
        { name: "SYNAPSE BURNOUT", ram: "4 RAM · 2.0s", desc: "Neural execute scaling with spent RAM" },
      ];
      this.innerHTML = `
        <gp-panel title="KIROSHI SCANNER" subtitle="MK.3 OPTIC" tone="accent">
          <div class="gp-scan-grid">
            <div class="gp-qh-list">
              ${hacks.map((h) => `
                <button class="gp-qh-btn" type="button" data-hack="${h.name}">
                  <div class="gp-qh-top"><span>${h.name}</span><span class="gp-num">${h.ram}</span></div>
                  <div class="gp-qh-desc">${h.desc}</div>
                </button>`).join("")}
            </div>
            <div>
              <div class="gp-dos-row"><span>TARGET</span><strong style="color:var(--gp-primary)">${target}</strong></div>
              <div class="gp-dos-row"><span>THREAT</span><strong style="color:var(--gp-danger)">HIGH // ARMORED</strong></div>
              <div class="gp-dos-row"><span>WEAKNESS</span><strong style="color:var(--gp-info)">SHOCK / EMP</strong></div>
              <div class="gp-dos-row"><span>BOUNTY</span><strong class="gp-num" style="color:var(--gp-primary)">€§ 350</strong></div>
              <div style="margin-top:10px"><gp-meter id="gpUploadMeter" label="UPLOAD" value="0" max="100" variant="xp"></gp-meter></div>
            </div>
          </div>
        </gp-panel>`;
      const meter = this.querySelector("#gpUploadMeter");
      this.querySelectorAll(".gp-qh-btn").forEach((b) => {
        b.addEventListener("click", () => {
          const hk = b.dataset.hack;
          meter.setAttribute("label", `UPLOADING ${hk}`);
          meter.setAttribute("value", "100");
          if (window.GameToast) window.GameToast.show(`QUICKHACK UPLOADED // ${hk}`);
          setTimeout(() => { meter.setAttribute("label", "UPLOAD"); meter.setAttribute("value", "0"); }, 1100);
        });
      });
    }
  }
  if (!customElements.get("gp-quickhack-scanner")) customElements.define("gp-quickhack-scanner", GPQuickhackScanner);
  /* @END:quickhack-scanner */

  /* @ORGANISM:shop-card */
  class GPShopCard extends HTMLElement {
    connectedCallback() { this.render(); }
    render() {
      const name = this.getAttribute("name") || "MELINOE";
      const cost = Number(this.getAttribute("cost") || 4);
      const traits = (this.getAttribute("traits") || "Arcane, Vanguard").split(",").map((s) => s.trim());
      const pair = this.hasAttribute("pair-ready");
      const tier = Math.max(1, Math.min(5, cost));
      this.innerHTML = `
        <div class="gp-shop-wrap" style="--shop-cost-color:var(--gp-tier${tier})">
          ${pair ? `<span class="gp-pair-banner">2-STAR READY</span>` : ""}
          <button class="gp-shop-btn" type="button">
            <div class="gp-shop-art">
              <div style="display:flex;flex-wrap:wrap;gap:4px">
                ${traits.map((t) => `<gp-tag tone="tier${tier}" label="${t}"></gp-tag>`).join("")}
              </div>
              <gp-tag tone="story" label="${cost}g"></gp-tag>
            </div>
            <div class="gp-shop-foot">
              <span>${name}</span>
              <span class="gp-num" style="color:var(--gp-primary)">BUY</span>
            </div>
          </button>
        </div>`;
      const btn = this.querySelector(".gp-shop-btn");
      btn.addEventListener("click", () => {
        btn.disabled = true;
        if (window.GameToast) window.GameToast.show(`PURCHASED // ${name} (${cost}g)`);
        this.dispatchEvent(new CustomEvent("gp-buy", { bubbles: true, detail: { name, cost } }));
      });
    }
  }
  if (!customElements.get("gp-shop-card")) customElements.define("gp-shop-card", GPShopCard);
  /* @END:shop-card */

  /* @ORGANISM:confirm-modal */
  class GPConfirmModal extends HTMLElement {
    connectedCallback() { this.render(); }
    open() {
      const bd = this.querySelector(".gp-modal-backdrop");
      bd.classList.add("open");
      const cancelBtn = this.querySelector('[data-role="cancel"] button');
      if (cancelBtn) cancelBtn.focus();
    }
    close() { this.querySelector(".gp-modal-backdrop").classList.remove("open"); }
    render() {
      const title = this.getAttribute("title") || "CONFIRM DISMANTLE";
      const msg = this.getAttribute("message") || "Dismantling Tier 5 Iconic chrome permanently destroys this implant. Continue?";
      const confirmLabel = this.getAttribute("confirm-label") || "DISMANTLE";
      this.innerHTML = `
        <div class="gp-modal-backdrop" role="dialog" aria-modal="true" aria-label="${title}">
          <div class="gp-modal-card">
            <gp-panel title="${title}" subtitle="DESTRUCTIVE ACTION" tone="danger">
              <p style="font-size:13.5px;color:var(--gp-ink-muted);line-height:1.48">${msg}</p>
              <div class="gp-modal-actions">
                <gp-button data-role="cancel" variant="secondary" action="cancel" block label="CANCEL"></gp-button>
                <gp-button data-role="confirm" variant="danger" action="confirm" block label="${confirmLabel}"></gp-button>
              </div>
            </gp-panel>
          </div>
        </div>`;
      this.querySelector('[data-role="cancel"]').addEventListener("gp-click", () => this.close());
      this.querySelector('[data-role="confirm"]').addEventListener("gp-click", () => {
        this.close();
        if (window.GameToast) window.GameToast.show(`CONFIRMED // ${confirmLabel}`, "danger");
        this.dispatchEvent(new CustomEvent("gp-confirm", { bubbles: true }));
      });
      window.addEventListener("keydown", (e) => {
        if (e.key === "Escape" && this.querySelector(".gp-modal-backdrop.open")) this.close();
      });
    }
  }
  if (!customElements.get("gp-confirm-modal")) customElements.define("gp-confirm-modal", GPConfirmModal);
  /* @END:confirm-modal */
})();
