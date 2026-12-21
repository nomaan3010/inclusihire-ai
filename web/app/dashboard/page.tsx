import type { Metadata } from "next";
import Link from "next/link";
import { redirect } from "next/navigation";
import { Building2, FileSearch, LogOut, Plus, ShieldCheck } from "lucide-react";
import { createClient } from "@/lib/supabase/server";
import { createWorkspace, signOut } from "./actions";
export const metadata:Metadata={title:"Workspace"};
type Membership={role:string;companies:{id:string;name:string}|null};
export default async function DashboardPage({searchParams}:{searchParams:Promise<{error?:string}>}) {
  const params=await searchParams;
  const supabase=await createClient();
  const {data:{user}}=await supabase.auth.getUser();
  if(!user) redirect("/login");
  const {data:memberships,error:membershipError}=await supabase.from("memberships").select("role,companies(id,name)").order("created_at",{ascending:true});
  const workspaces=(memberships||[]) as Membership[];
  const companies=workspaces.map(item=>item.companies).filter((item):item is {id:string;name:string}=>Boolean(item));
  const ids=companies.map(company=>company.id);
  let audits:{id:string;role_title:string;inclusivity_score:number;clarity_score:number;created_at:string}[]=[];
  if(ids.length) {
    const {data}=await supabase.from("audit_reports").select("id,role_title,inclusivity_score,clarity_score,created_at").in("company_id",ids).order("created_at",{ascending:false}).limit(8);
    audits=data||[];
  }
  const count=audits.length;
  const inclusion=count?Math.round(audits.reduce((sum,item)=>sum+item.inclusivity_score,0)/count):null;
  const clarity=count?Math.round(audits.reduce((sum,item)=>sum+item.clarity_score,0)/count):null;
  return <main className="dashboard">
    <header className="dash-nav"><div className="container nav" style={{border:0}}>
      <Link href="/" className="brand"><span className="brand-mark">✳</span>InclusiHire <span style={{color:"#087f82"}}>AI</span></Link>
      <div style={{display:"flex",alignItems:"center",gap:16}}><span style={{color:"#71828d",fontSize:11}}>{user.email}</span><form action={signOut}><button className="btn btn-outline" type="submit"><LogOut size={14}/> Sign out</button></form></div>
    </div></header>
    <div className="container dash-content">
      <div className="dash-heading"><div><div className="eyebrow">Company workspace</div><h1>Your hiring workspace</h1><p>Review activity and manage your organisation's private workspace.</p></div><span style={{color:"#81909a",fontSize:11}}>Signed in securely</span></div>
      {params.error&&<div className="error">{params.error==="company-name"?"Enter a company name between 2 and 160 characters.":"We couldn't create the workspace. Please try again."}</div>}
      {membershipError&&<div className="error">Your workspace memberships could not be loaded. Please refresh or contact your administrator.</div>}
      <div className="stat-grid"><div className="stat"><span>RECENT SAVED AUDITS</span><strong>{count}</strong></div><div className="stat"><span>AVERAGE INCLUSIVITY INDICATOR</span><strong>{inclusion===null?"—":inclusion}</strong></div><div className="stat"><span>AVERAGE CLARITY INDICATOR</span><strong>{clarity===null?"—":clarity}</strong></div></div>
      <div style={{display:"grid",gridTemplateColumns:"minmax(0,1.15fr) minmax(280px,.85fr)",gap:16}}>
        <section className="panel"><div style={{display:"flex",alignItems:"center",justifyContent:"space-between",gap:12}}><div><h2>Recent audit activity</h2><p style={{margin:"5px 0 0"}}>The latest reports saved to your company workspaces.</p></div><span className="preview-tag">PRIVATE</span></div>
          {audits.length?audits.map(audit=><div key={audit.id} style={{display:"flex",justifyContent:"space-between",gap:16,borderTop:"1px solid #edf1f3",padding:"15px 0",marginTop:12}}><div><strong style={{fontSize:12}}>{audit.role_title}</strong><div style={{color:"#8a99a2",fontSize:10,marginTop:5}}>{new Date(audit.created_at).toLocaleDateString("en-IN",{day:"numeric",month:"short",year:"numeric"})}</div></div><div style={{textAlign:"right",fontSize:10,color:"#657985"}}>Inclusion <b style={{color:"#087f82"}}>{audit.inclusivity_score}</b><br/>Clarity <b style={{color:"#087f82"}}>{audit.clarity_score}</b></div></div>):<div className="audit-empty"><FileSearch size={22} style={{margin:"0 auto 10px",color:"#8aa1a9"}}/><strong style={{display:"block",color:"#526976",marginBottom:5}}>Your audit activity will appear here</strong>Saved reports will be listed here once the audit workspace is enabled.</div>}
        </section>
        <aside style={{display:"grid",alignContent:"start",gap:16}}>
          <section className="panel"><div className="feature-icon"><Building2 size={18}/></div><h2 style={{marginTop:14}}>Your organisations</h2><p>Each organisation has its own private report space.</p>
            {companies.length?companies.map(company=><div key={company.id} style={{borderTop:"1px solid #edf1f3",padding:"12px 0",marginTop:10,display:"flex",justifyContent:"space-between",alignItems:"center"}}><strong style={{fontSize:12}}>{company.name}</strong><span className="preview-tag">{workspaces.find(item=>item.companies?.id===company.id)?.role?.replace("_"," ")}</span></div>):<p style={{color:"#8a99a2"}}>No organisation has been created yet.</p>}
            <form action={createWorkspace} className="workspace-form"><input name="company_name" aria-label="Company name" placeholder="Company or organisation name" minLength={2} maxLength={160} required/><button className="btn btn-primary" type="submit"><Plus size={14}/> Add workspace</button></form>
          </section>
          <section className="panel"><div className="feature-icon"><ShieldCheck size={18}/></div><h2 style={{marginTop:14}}>Human review stays essential</h2><p>InclusiHire provides decision-support indicators, not legal conclusions or hiring recommendations. Review every finding against the actual role and organisational context.</p><Link href="/" style={{color:"#087f82",fontSize:11,fontWeight:800}}>Product overview</Link></section>
        </aside>
      </div>
    </div>
  </main>;
}
