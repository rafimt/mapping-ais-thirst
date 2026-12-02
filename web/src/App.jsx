import { useEffect, useState } from "react";
import MapView from "./MapView.jsx";
import { LAYERS } from "./layers.js";
import { listNotes, addNote, deleteNote, adminLogin, adminLogout, onAdminChange, exportCsv, exportGeoJson, SHARED } from "./notes.js";

const GROUPS = ["Data centres", "Water", "People", "Governance"];

function Swatch({ l }) {
  return <span className={"sw " + (l.kind === "line" ? "ln" : l.kind === "fill" ? "sq" : "")} style={{ background: l.color }} />;
}

function Detail({ site, onClose }) {
  const hasMw = site.mw_sourced != null;
  return (
    <div className="card detail">
      <button className="x" onClick={onClose} aria-label="Close">×</button>
      <h3>{site.name}</h3>
      <p className="mut">{site.operator || "Operator unknown"}{site.postcode ? " · " + site.postcode : ""}</p>
      {hasMw ? (
        <>
          <div className="big">{site.mw_sourced} MW</div>
          <div className="mut">{site.mw_basis === "it" ? "IT load" : "Facility power"} · {site.mw_conf}</div>
          <p className="sm"><a href={site.mw_url} target="_blank" rel="noreferrer">Source of the MW figure</a></p>
        </>
      ) : <p><b>No public power figure found for this site.</b></p>}
      <dl>
        <dt>Buildings</dt><dd>{site.buildings}</dd>
        <dt>Water use (est.)</dt><dd>{site.water_lpd != null
          ? <>{(site.water_lpd / 1000).toFixed(0)} m³/day — estimate based on Equinix 2023 WUE (1.4 L/kWh). Actual figure not public.</>
          : "No public power figure — cannot estimate."}</dd>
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
  const [selected, setSelected] = useState(null);
  const [notes, setNotes] = useState([]);
  const [addMode, setAddMode] = useState(false);
  const [draft, setDraft] = useState(null);
  const [err, setErr] = useState("");
  const [basemap, setBasemap] = useState("light");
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
            <h2>Data centre power</h2>
            <p className="mut sm">Circle area is proportional to published power (MW). Estimated daily water use is shown where MW is public, using Equinix 2023 WUE (1.4 L/kWh). Actual consumption not public for any site.</p>
            <ul className="legend plain">
              <li><i className="dot red" />Solid circle: MW from a cited source (click for the source)</li>
              <li><i className="dot hollow" />Dashed grey circle: no public MW figure found</li>
            </ul>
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
          <section>
            <h2>Basemap</h2>
            <div className="row2">
              {["light","dark"].map(b=><button key={b} className={"bm-btn"+(basemap===b?" on":"")} onClick={()=>setBasemap(b)}>{b.charAt(0).toUpperCase()+b.slice(1)}</button>)}
            </div>
          </section>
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
        <MapView visible={visible} onSelect={setSelected} selected={selected} notes={notes}
          addMode={addMode} onPick={(ll) => { setDraft(ll); setAddMode(false); }} basemap={basemap} />
        {selected && <Detail site={selected} onClose={() => setSelected(null)} />}
      </main>
    </div>
  );
}
