import { useState } from 'react'
import { Link, Route, Routes } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { api } from './api'
import type { Analysis, Appliance, Household } from './types'

const householdSchema = z.object({
  state: z.string().min(1), city: z.string().min(1), discom: z.string().min(1),
  consumer_category: z.string().min(1), sanctioned_load: z.coerce.number().positive(),
  smart_meter_available: z.boolean(), monthly_bill: z.coerce.number().nonnegative(),
  monthly_consumption: z.coerce.number().nonnegative(), consent_given: z.boolean().refine(v => v, 'Consent is required')
})

type HouseholdForm = z.infer<typeof householdSchema>

const applianceSchema = z.object({
  appliance_type: z.string().min(1), quantity: z.coerce.number().int().positive(), rated_power: z.coerce.number().positive(),
  average_operating_hours: z.coerce.number().positive().max(24), operating_frequency: z.enum(['daily', 'weekly', 'monthly']),
  required_duration: z.coerce.number().positive().max(24), preferred_start_time: z.string().regex(/^([01][0-9]|2[0-3]):[0-5][0-9]$/),
  preferred_end_time: z.string().regex(/^([01][0-9]|2[0-3]):[0-5][0-9]$/), is_flexible: z.boolean(), is_essential: z.boolean()
})

function Layout({ children }: { children: React.ReactNode }) {
  return <div className="app-shell"><header><Link className="brand" to="/">Energy Optimiser</Link><nav><Link to="/">New analysis</Link><Link to="/history">History</Link></nav></header><main>{children}</main></div>
}

function Home() {
  const [household, setHousehold] = useState<Household | null>(null)
  const [appliances, setAppliances] = useState<Appliance[]>([])
  const [analysis, setAnalysis] = useState<Analysis | null>(null)
  const [status, setStatus] = useState('')
  const householdForm = useForm<z.input<typeof householdSchema>, unknown, z.output<typeof householdSchema>>({ resolver: zodResolver(householdSchema), defaultValues: { smart_meter_available: false, consent_given: false } })
  const applianceForm = useForm<z.input<typeof applianceSchema>, unknown, z.output<typeof applianceSchema>>({ resolver: zodResolver(applianceSchema), defaultValues: { appliance_type: '', quantity: 1, rated_power: 0, average_operating_hours: 1, operating_frequency: 'daily', required_duration: 1, preferred_start_time: '18:00', preferred_end_time: '20:00', is_flexible: false, is_essential: false } })

  async function submitHousehold(values: z.output<typeof householdSchema>) {
    setStatus('Saving household...')
    try {
      const created = await api<Household>('/api/households', { method: 'POST', body: JSON.stringify(values) })
      setHousehold(created)
      setStatus(`Saved as ${created.household_code}`)
    } catch (error) { setStatus(error instanceof Error ? error.message : 'Could not save household') }
  }

  async function addAppliance(values: z.output<typeof applianceSchema>) {
    if (!household) return
    setStatus('Adding appliance...')
    try {
      const created = await api<Appliance>(`/api/households/${household.id}/appliances`, { method: 'POST', body: JSON.stringify(values) })
      setAppliances(items => [...items, created])
      applianceForm.reset({ appliance_type: '', quantity: 1, rated_power: 0, average_operating_hours: 1, operating_frequency: 'daily', required_duration: 1, preferred_start_time: '18:00', preferred_end_time: '20:00', is_flexible: false, is_essential: false })
      setStatus('Appliance saved')
    } catch (error) { setStatus(error instanceof Error ? error.message : 'Could not add appliance') }
  }

  async function analyse() {
    if (!household) return
    setStatus('Running analysis...')
    try {
      const result = await api<Analysis>(`/api/households/${household.id}/analyse`, { method: 'POST' })
      setAnalysis(result)
      setStatus('Analysis saved')
    } catch (error) { setStatus(error instanceof Error ? error.message : 'Could not run analysis') }
  }

  return <>
    <section className="intro"><div><p className="eyebrow">Household energy planning</p><h1>Find lower-cost operating windows.</h1></div>{household && <div className="household-code"><span>Household code</span><strong>{household.household_code}</strong></div>}</section>

    {!household ? <form className="panel" onSubmit={householdForm.handleSubmit(submitHousehold)}>
      <div className="section-heading"><h2>Household information</h2><p>Required details are saved only after you give consent.</p></div>
      <div className="form-grid">
        <label>State<input {...householdForm.register('state')} placeholder="Maharashtra" /></label>
        <label>City<input {...householdForm.register('city')} placeholder="Pune" /></label>
        <label>DISCOM<input {...householdForm.register('discom')} placeholder="Experimental DISCOM" /></label>
        <label>Consumer category<select {...householdForm.register('consumer_category')}><option value="">Select</option><option>Residential</option><option>Residential - BPL</option></select></label>
        <label>Sanctioned load (kW)<input type="number" step="0.1" {...householdForm.register('sanctioned_load')} /></label>
        <label>Monthly bill (₹)<input type="number" {...householdForm.register('monthly_bill')} /></label>
        <label>Monthly consumption (kWh)<input type="number" {...householdForm.register('monthly_consumption')} /></label>
        <label className="check"><input type="checkbox" {...householdForm.register('smart_meter_available')} /> Smart meter available</label>
        <label className="check consent"><input type="checkbox" {...householdForm.register('consent_given')} /> I consent to saving this household information</label>
      </div>
      {householdForm.formState.errors.consent_given && <p className="error">Consent is required.</p>}
      <button className="primary" type="submit">Save household</button>
    </form> : <>
      <form className="panel" onSubmit={applianceForm.handleSubmit(addAppliance)}>
        <div className="section-heading"><h2>Add appliance</h2><p>Use your meter label or a measured estimate for rated power.</p></div>
        <div className="form-grid appliance-grid">
          <label>Appliance<select {...applianceForm.register('appliance_type')}><option value="">Select</option>{['AC','Ceiling fan','LED bulb','Tube light','Television','Refrigerator','Washing machine','Mobile charger','Geyser','EV charger'].map(x => <option key={x}>{x}</option>)}</select></label>
          <label>Quantity<input type="number" {...applianceForm.register('quantity')} /></label>
          <label>Rated power (W)<input type="number" {...applianceForm.register('rated_power')} /></label>
          <label>Daily hours<input type="number" step="0.25" {...applianceForm.register('average_operating_hours')} /></label>
          <label>Frequency<select {...applianceForm.register('operating_frequency')}><option value="daily">Daily</option><option value="weekly">Weekly</option><option value="monthly">Monthly</option></select></label>
          <label>Required duration (h)<input type="number" step="0.25" {...applianceForm.register('required_duration')} /></label>
          <label>Preferred start<input type="time" {...applianceForm.register('preferred_start_time')} /></label>
          <label>Preferred end<input type="time" {...applianceForm.register('preferred_end_time')} /></label>
          <label className="check"><input type="checkbox" {...applianceForm.register('is_flexible')} /> Flexible schedule</label>
          <label className="check"><input type="checkbox" {...applianceForm.register('is_essential')} /> Essential appliance</label>
        </div>
        <button className="secondary" type="submit">Add appliance</button>
      </form>

      <section className="panel appliance-list"><div className="section-heading"><h2>Appliances</h2><p>{appliances.length} added</p></div>{appliances.length === 0 ? <p className="empty">No appliances added yet.</p> : <table><thead><tr><th>Appliance</th><th>Power</th><th>Hours</th><th>Schedule</th></tr></thead><tbody>{appliances.map((a, i) => <tr key={i}><td>{a.appliance_type}</td><td>{a.rated_power} W × {a.quantity}</td><td>{a.average_operating_hours} h</td><td>{a.preferred_start_time}–{a.preferred_end_time}</td></tr>)}</tbody></table>}<button className="primary" onClick={analyse} disabled={appliances.length === 0}>Analyse household</button></section>
    </>}

    {status && <p className="status" role="status">{status}</p>}
    {analysis && <section className="results"><div className="section-heading"><h2>Analysis results</h2><p>Financial savings and energy savings are reported separately.</p></div><div className="metrics"><article><span>Daily use</span><strong>{analysis.baseline_daily_consumption} kWh</strong></article><article><span>Monthly use</span><strong>{analysis.baseline_monthly_consumption} kWh</strong></article><article><span>Current cost</span><strong>₹{analysis.baseline_monthly_cost}</strong></article><article><span>Optimised cost</span><strong>₹{analysis.optimised_monthly_cost}</strong></article></div><div className="chart"><ResponsiveContainer width="100%" height={220}><BarChart data={[{name:'Current', cost:analysis.baseline_monthly_cost},{name:'Recommended', cost:analysis.optimised_monthly_cost}]}><CartesianGrid strokeDasharray="3 3" /><XAxis dataKey="name" /><YAxis /><Tooltip /><Bar dataKey="cost" fill="#1f6f54" /></BarChart></ResponsiveContainer></div><div className="recommendations"><h3>Recommendations</h3>{analysis.recommendations.length === 0 ? <p>No cheaper shift was found. Your original schedule has been retained.</p> : analysis.recommendations.map((r, i) => <article key={i}><strong>{r.recommendation_type}</strong><p>{r.explanation}</p><span>Suggested: {r.recommended_start_time}–{r.recommended_end_time}</span></article>)}</div></section>}
  </>
}

function History() {
  const [householdCode, setHouseholdCode] = useState('')
  const [households, setHouseholds] = useState<Household[]>([])
  const [runs, setRuns] = useState<Analysis[]>([])
  const [status, setStatus] = useState('')
  async function load() {
    setStatus('Loading...')
    try {
      const all = await api<Household[]>('/api/households')
      setHouseholds(all)
      const match = all.find(h => h.household_code === householdCode.trim())
      if (!match) { setRuns([]); setStatus('No household matches that code') ; return }
      const data = await api<Analysis[]>(`/api/households/${match.id}/analyses`)
      setRuns(data)
      setStatus(`${data.length} analysis run(s) found`)
    } catch (error) { setStatus(error instanceof Error ? error.message : 'Could not load history') }
  }
  return <section className="panel"><div className="section-heading"><h2>Previous analyses</h2><p>Resume a household using its unique code.</p></div><div className="resume"><input value={householdCode} onChange={e => setHouseholdCode(e.target.value)} placeholder="HH-XXXXXXXX" /><button className="secondary" onClick={load}>Load history</button></div>{status && <p className="status">{status}</p>}<div className="history-list">{runs.map(run => <article key={run.id}><div><span>Analysis #{run.id}</span><strong>₹{run.optimised_monthly_cost}</strong></div><p>{run.baseline_monthly_consumption} kWh baseline · {run.estimated_cost_saved} ₹ estimated saving</p></article>)}</div>{households.length > 0 && <p className="hint">Available codes: {households.map(h => h.household_code).join(', ')}</p>}</section>
}

export default function App() {
  return <Layout><Routes><Route path="/" element={<Home />} /><Route path="/history" element={<History />} /></Routes></Layout>
}
