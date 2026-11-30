import { useEffect, useState } from "react";
import MapView from "./MapView.jsx";
import { LAYERS } from "./layers.js";
import { SCENARIOS, estimateSite, fmtLitres, PERSON_L_DAY } from "./estimate.js";
import { listNotes, addNote, deleteNote, adminLogin, adminLogout, onAdminChange, exportCsv, exportGeoJson, SHARED } from "./notes.js";

const GROUPS = ["Data centres", "Water", "People", "Governance"];

function Swatch({ l }) {
  return <span className={"sw " + (l.kind === "line" ? "ln" : l.kind === "fill" ? "sq" : "")} style={{ background: l.color }} />;
}

function Detail({ site, scenario, onClose }) {
  const e = estimateSite(site);
  const max = e.high || 1;
  const sourced = site.mw_sourced != null;
  return (
    <div className="card detail">
      <button className="x" onClick={onClose} aria-label="Close">×</button>
      <h3>{site.name}</h3>
      <p className="mut">{site.operator || "Operator unknown"}{site.postcode ? " · " + site.postcode : ""}</p>
      <div className="est-head"><span className="est-tag">ESTIMATE</span> water use, {SCENARIOS[scenario].label.toLowerCase()} case</div>
      <div className="big">{fmtLitres(e[scenario])}</div>
      <div className="mut">equal to the home water use of about {Math.round(e[scenario] / PERSON_L_DAY).toLocaleString()} people (136.5 L/person/day, England 2024-25)</div>
      {["low", "central", "high"].map((k) => (
        <div key={k} className={"bar" + (k === scenario ? " cur" : "")}>
          <span>{SCENARIOS[k].label}</span><i style={{ width: Math.max(2, (e[k] / max) * 100) + "%" }} /><b>{fmtLitres(e[k])}</b>
        </div>))}
      <dl>
        <dt>Power</dt><dd>{sourced ? <>{site.mw_sourced} MW {site.mw_basis === "it" ? "IT load" : "facility"}, <b>{site.mw_conf}</b>. <a href={site.mw_url} target="_blank" rel="noreferrer">Source</a></> : `Not published. Derived from ${Number(site.footprint_m2).toLocaleString()} m² footprint`}</dd>
        <dt>Buildings</dt><dd>{site.buildings}</dd>
        <dt>Cooling</dt><dd>Unknown. Range covers waterless to evaporative.</dd>
      </dl>
    </div>
  );
}

function Notes({ notes, addMode, setAddMode, draft, setDraft, onSave }) {
  const [text, setText] = useState(""), [author, setAuthor] = useState("");
  const save = async () => { await onSave({ text: text.trim(), author: author.trim() || null }); setText(""); };
  return (
    <section>
      <h2>Notes {SHARED ? "(shared)" : "(this browser only)"}</h2>
      {!draft ? (
        <button className={"btn" + (addMode ? " on" : "")} onClick={() => setAddMode(!addMode)}>
          {addMode ? "Click the map to place a note…" : "＋ Add a note"}
        </button>
      ) : (
        <div className="card form">
          <input placeholder="Your name (optional)" maxLength={60} value={author} onChange={(e) => setAuthor(e.target.value)} />
          <textarea placeholder="Write a note (300 characters)" maxLength={300} rows={3} value={text} onChange={(e) => setText(e.target.value)} autoFocus />
          <div className="row2">
            <button className="btn on" disabled={!text.trim()} onClick={save}>Save</button>
            <button className="btn" onClick={() => setDraft(null)}>Cancel</button>
          </div>
        </div>)}
      <div className="row2 sm">
        <span className="mut">{notes.length} notes on the map</span>
      </div>
    </section>
  );
}

function Admin({ notes, onDelete }) {
  const [isAdmin, setIsAdmin] = useState(false), [open, setOpen] = useState(false);
  const [email, setEmail] = useState(""), [pw, setPw] = useState(""), [msg, setMsg] = useState("");
  useEffect(() => onAdminChange(setIsAdmin), []);
  if (!SHARED) return null; // without Supabase there is no way to protect an admin role
  const login = async (e) => {
    e.preventDefault();
    try { await adminLogin(email, pw); setPw(""); setMsg(""); } catch (x) { setMsg("Sign in failed: " + x.message); }
  };
  if (!isAdmin) return open ? (
    <form className="card form" onSubmit={login}>
      <input type="email" placeholder="Admin email" autoComplete="username" value={email} onChange={(e) => setEmail(e.target.value)} />
      <input type="password" placeholder="Password" autoComplete="current-password" value={pw} onChange={(e) => setPw(e.target.value)} />
      <div className="row2"><button className="btn on" type="submit" disabled={!email || !pw}>Sign in</button>
        <button className="btn" type="button" onClick={() => setOpen(false)}>Cancel</button></div>
      {msg && <p className="err">{msg}</p>}
    </form>
  ) : <button className="link" onClick={() => setOpen(true)}>Admin sign in</button>;
  return (
    <section>
      <h2>Admin: all notes</h2>
      <div className="row2 sm">
        <button className="link" onClick={() => exportCsv(notes)} disabled={!notes.length}>Export CSV</button>
        <button className="link" onClick={() => exportGeoJson(notes)} disabled={!notes.length}>Export GeoJSON</button>
        <button className="link" onClick={adminLogout}>Sign out</button>
      </div>
      <ul className="notelist">
        {notes.map((n) => (
          <li key={n.id}>
            <b>{n.author || "Anonymous"}</b> <span className="mut">{new Date(n.created_at).toLocaleString()}</span>
            <div>{n.text}</div>
            <button className="link danger" onClick={() => window.confirm("Delete this note?") && onDelete(n.id)}>Delete</button>
          </li>))}
        {!notes.length && <li className="mut">No notes yet.</li>}
      </ul>
    </section>
  );
}

export default function App() {
  const [visible, setVisible] = useState(() => Object.fromEntries(LAYERS.map((l) => [l.id, l.on])));
  const [scenario, setScenario] = useState("central");
  const [selected, setSelected] = useState(null);
  const [notes, setNotes] = useState([]);
  const [addMode, setAddMode] = useState(false);
  const [draft, setDraft] = useState(null);
  const [err, setErr] = useState("");
  useEffect(() => { listNotes().then(setNotes).catch((e) => setErr("Could not load notes: " + e.message)); }, []);
  const saveNote = async (n) => {
    try { setNotes([await addNote({ ...n, lat: draft.lat, lon: draft.lng }), ...notes]); setDraft(null); setErr(""); }
    catch (e) { setErr("Could not save note: " + e.message); }
  };

  const removeNote = async (id) => {
    try { await deleteNote(id); setNotes(notes.filter((n) => n.id !== id)); setErr(""); }
    catch (e) { setErr("Could not delete note: " + e.message); }
  };

  return (
    <div id="app">
      <aside>
        <header>
          <h1>Mapping AI's Thirst</h1>
          <p>Data centres, water and who governs it, London to Slough</p>
        </header>
        <div className="scroll">
          <section>
            <h2>Water estimate scenario</h2>
            <div className="seg">{Object.entries(SCENARIOS).map(([k, s]) =>
              <button key={k} className={k === scenario ? "on" : ""} onClick={() => setScenario(k)}>{s.label}</button>)}</div>
            <p className="mut sm">Circle area = estimated litres per day. Operators rarely publish site water use, so every figure is an <b>estimate</b>. Solid outline: power from a cited source. Dashed outline: power guessed from building footprint.</p>
            <details className="how">
              <summary>How are these estimated?</summary>
              <p>Litres per day = power (MW) x 24 h x utilisation / PUE x WUE. Power is a cited figure where one exists, otherwise a guess from building footprint. WUE (litres per kWh of IT power) is 0.1, 0.36 or 1.8 for Low, Central, High. Only 0.36 (US average, Lawrence Berkeley National Laboratory 2024) is read from a source; the others and the utilisation, PUE and footprint values are assumptions. Nothing here is measured.</p>
              <p>Full note: <code>docs/ESTIMATES_NOTE.md</code> in the project repository.</p>
            </details>
          </section>
          {GROUPS.map((g) => (
            <section key={g}>
              <h2>{g}</h2>
              {LAYERS.filter((l) => l.group === g).map((l) => (
                <label key={l.id} className="row" title={l.note}>
                  <input type="checkbox" checked={visible[l.id]} onChange={(e) => setVisible({ ...visible, [l.id]: e.target.checked })} />
                  <Swatch l={l} /><span className="n">{l.label}</span>
                </label>))}
              {LAYERS.filter((l) => l.group === g && l.colorBy && visible[l.id]).map((l) => (
                <ul key={l.id} className="legend">
                  {Object.entries(l.colorBy.colors).map(([name, c]) => <li key={name}><i style={{ background: c }} />{name}</li>)}
                  <li className="mut">Licence not stated by the publisher. Planning zones, not legal supply areas.</li>
                </ul>))}
            </section>))}
          <Notes notes={notes} addMode={addMode} setAddMode={setAddMode} draft={draft} setDraft={setDraft} onSave={saveNote} />
          <Admin notes={notes} onDelete={removeNote} />
          {err && <p className="err">{err}</p>}
          <p className="mut sm foot">
            © OpenStreetMap contributors, data under the <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer">Open Database Licence</a>.
            © Environment Agency copyright and/or database right 2015. All rights reserved.
            Source: Office for National Statistics licensed under the Open Government Licence v.3.0. Contains OS data © Crown copyright and database right 2024.
            Water resource zones: Contains Environment Agency information © Environment Agency and/or database rights. Some information used in this dataset is © water companies. No licence is provided by the publisher.
            Licence: <a href="https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/" target="_blank" rel="noreferrer">OGL v3.0</a>. Draft for review.
          </p>
        </div>
      </aside>
      <main>
        <MapView visible={visible} scenario={scenario} onSelect={setSelected} selected={selected} notes={notes}
          addMode={addMode} onPick={(ll) => { setDraft(ll); setAddMode(false); }} />
        {selected && <Detail site={selected} scenario={scenario} onClose={() => setSelected(null)} />}
      </main>
    </div>
  );
}
