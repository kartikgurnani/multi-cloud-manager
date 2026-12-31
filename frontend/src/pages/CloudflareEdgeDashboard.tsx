import { useEffect, useState } from "react";
import { api } from "../api";
import type { CloudAccount } from "../types";

interface Zone {
  id: string; name: string; status: string; paused: boolean; type: string; plan: string; account_id: string;
}
interface DnsRecord {
  id: string; zone_id: string; type: string; name: string; content: string;
  ttl: number; proxied: boolean | null; locked: boolean;
}

export default function CloudflareEdgeDashboard() {
  const [accounts, setAccounts] = useState<CloudAccount[]>([]);
  const [accountId, setAccountId] = useState("");
  const [zones, setZones] = useState<Zone[]>([]);
  const [selectedZone, setSelectedZone] = useState("");
  const [records, setRecords] = useState<DnsRecord[]>([]);
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const cloudflareAccounts = accounts.filter(a => a.provider === "cloudflare");

  useEffect(() => {
    api.accounts().then((items: CloudAccount[]) => {
      const filtered = items.filter(a => a.provider === "cloudflare");
      setAccounts(items);
      if (filtered.length) setAccountId(filtered[0].id);
    }).catch((e: any) => setMessage(String(e.message || e)));
  }, []);

  const loadZones = async () => {
    if (!accountId) return;
    setBusy(true); setMessage(""); setSelectedZone(""); setRecords([]);
    try {
      const result = await api.edgeZones(accountId);
      setZones(result.zones || []);
      setMessage(`${(result.zones || []).length} zones loaded.`);
    } catch (e: any) { setMessage(String(e.message || e)); }
    finally { setBusy(false); }
  };

  useEffect(() => { if (accountId) loadZones(); }, [accountId]);

  const loadRecords = async (zoneId: string) => {
    setSelectedZone(zoneId); setRecords([]); setMessage("");
    try {
      const result = await api.edgeDnsRecords(accountId, zoneId);
      setRecords(result.records || []);
      setMessage(`${(result.records || []).length} DNS records loaded.`);
    } catch (e: any) { setMessage(String(e.message || e)); }
  };

  return (<div>
    <h1>Cloudflare Edge</h1>
    <p className="muted">Read-only zone and DNS inventory. Configuration changes are intentionally disabled in this increment.</p>
    {message && <div className="muted">{message}</div>}
    <label>Cloudflare account
      <select value={accountId} onChange={e => setAccountId(e.target.value)}>
        {cloudflareAccounts.map(a => <option key={a.id} value={a.id}>{a.name}</option>)}
      </select>
    </label>
    {!cloudflareAccounts.length && <p className="muted">Connect a Cloudflare account in Cloud Accounts to view zones.</p>}
    <div style={{ display: "flex", gap: 12, alignItems: "center", margin: "16px 0" }}>
      <h2 style={{ margin: 0 }}>Zones</h2>
      <button className="ghost" disabled={!accountId || busy} onClick={loadZones}>{busy ? "Loading…" : "Refresh zones"}</button>
    </div>
    <table><thead><tr><th>Zone</th><th>Status</th><th>Type</th><th>Plan</th><th>Paused</th><th></th></tr></thead>
      <tbody>{zones.map(zone => <tr key={zone.id}>
        <td>{zone.name}</td><td>{zone.status}</td><td>{zone.type || "—"}</td><td>{zone.plan || "—"}</td><td>{zone.paused ? "Yes" : "No"}</td>
        <td><button className="ghost" onClick={() => loadRecords(zone.id)}>View DNS</button></td>
      </tr>)}</tbody>
    </table>
    {selectedZone && <><h2>DNS records</h2><table><thead><tr><th>Type</th><th>Name</th><th>Content</th><th>TTL</th><th>Proxied</th></tr></thead>
      <tbody>{records.map(record => <tr key={record.id}><td>{record.type}</td><td>{record.name}</td><td style={{ overflowWrap: "anywhere" }}>{record.content}</td><td>{record.ttl}</td><td>{record.proxied === null ? "—" : record.proxied ? "Yes" : "No"}</td></tr>)}</tbody>
    </table></>}
  </div>);
}
