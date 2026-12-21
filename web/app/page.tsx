import Link from "next/link";
import { ArrowRight, Check, FileSearch, ShieldCheck, Sparkles, Users, Workflow } from "lucide-react";

export default function HomePage() {
  return <main>
    <header className="container nav">
      <Link href="/" className="brand"><span className="brand-mark">✳</span>InclusiHire <span style={{color:"#087f82"}}>AI</span></Link>
      <nav className="nav-links" aria-label="Main navigation"><a href="#how-it-works">How it works</a><a href="#capabilities">Capabilities</a><Link className="btn btn-outline" href="/login">Sign in</Link><Link className="btn btn-primary" href="/signup">Get started <ArrowRight size={15}/></Link></nav>
    </header>
    <section className="hero"><div className="container hero-grid"><div>
      <span className="eyebrow"><Sparkles size={13}/> Inclusive hiring intelligence</span>
      <h1>Better job descriptions. <span>More open doors.</span></h1>
      <p className="hero-copy">Give your hiring team a clearer way to review job descriptions, spot avoidable barriers and make every requirement easier to understand.</p>
      <div className="hero-actions"><Link href="/signup" className="btn btn-primary">Create your workspace <ArrowRight size={16}/></Link><a href="#how-it-works" className="btn btn-outline">See how it works</a></div>
      <p className="trust-line">Evidence-led reviews · Company workspaces · Human judgement stays in control</p>
    </div><div className="preview">
      <div className="preview-top"><div><div className="preview-title">Job description review</div><div style={{color:"#8a99a2",fontSize:10,marginTop:4}}>Senior People Operations Manager</div></div><span className="preview-tag">REVIEW SUMMARY</span></div>
      <div className="score-row"><div className="score-card"><div className="score-label">INCLUSIVITY INDICATOR</div><div className="score-number">86<small> / 100</small></div></div><div className="score-card"><div className="score-label">CLARITY INDICATOR</div><div className="score-number">92<small> / 100</small></div></div></div>
      <div className="finding"><span className="finding-dot"/><div><strong>Review an unnecessary barrier</strong><p>Clarify whether the listed years of experience are essential to the role.</p></div></div>
      <div className="finding"><span className="finding-dot" style={{background:"#4c9a89"}}/><div><strong>Make the requirement more specific</strong><p>Replace vague culture-fit language with observable, job-related behaviours.</p></div></div>
      <div className="finding"><span className="finding-dot" style={{background:"#5c8fb8"}}/><div><strong>Keep the human context</strong><p>Review suggestions against the real responsibilities and needs of the role.</p></div></div>
      <div style={{borderTop:"1px solid #edf1f3",marginTop:8,paddingTop:14,display:"flex",alignItems:"center",gap:7,color:"#08746f",fontSize:10,fontWeight:700}}><ShieldCheck size={14}/> Illustrative preview · not a real assessment</div>
    </div></div></section>
    <section className="section" id="capabilities"><div className="container"><div className="section-head"><span className="eyebrow">A more thoughtful review process</span><h2>Practical support for better hiring communication.</h2><p>Bring structure to job-description reviews without replacing the expertise, context or accountability of your people team.</p></div>
      <div className="feature-grid"><article className="feature"><div className="feature-icon"><FileSearch size={19}/></div><h3>Evidence-led findings</h3><p>See the exact wording that may create an avoidable barrier, with a clear explanation and a suggested alternative.</p></article>
      <article className="feature"><div className="feature-icon"><Workflow size={19}/></div><h3>Clearer job descriptions</h3><p>Prepare a more welcoming rewrite while preserving the role's actual requirements and employer-provided facts.</p></article>
      <article className="feature"><div className="feature-icon"><Users size={19}/></div><h3>Structured interviews</h3><p>Build consistent, role-relevant behavioural questions and observable indicators for human review.</p></article>
      <article className="feature"><div className="feature-icon"><ShieldCheck size={19}/></div><h3>Private company spaces</h3><p>Keep saved reports inside company workspaces with access controlled by database security policies.</p></article>
      <article className="feature"><div className="feature-icon"><Check size={19}/></div><h3>Explainable indicators</h3><p>Use transparent indicators to guide review—not as a legal determination or a hiring decision.</p></article>
      <article className="feature"><div className="feature-icon"><Sparkles size={19}/></div><h3>Human judgement first</h3><p>AI can help surface language worth reviewing. Your team decides what is relevant to the role.</p></article></div>
    </div></section>
    <section className="section section-soft" id="how-it-works"><div className="container"><div className="section-head"><span className="eyebrow">Simple by design</span><h2>From first draft to a more considered description.</h2><p>A focused workflow that gives reviewers useful context at each stage.</p></div>
      <div className="steps"><article className="step"><span className="step-no">01 / ADD</span><h3>Bring in a job description</h3><p>Paste the role description or upload a supported document for review.</p></article><article className="step"><span className="step-no">02 / REVIEW</span><h3>Understand the language</h3><p>Review evidence, explanations, clarity opportunities and suggested alternatives.</p></article><article className="step"><span className="step-no">03 / IMPROVE</span><h3>Refine with your team</h3><p>Use the rewrite and structured questions as a starting point for human review.</p></article></div>
    </div></section>
    <section className="section"><div className="container"><div className="cta"><div><h2>Make the next job description clearer.</h2><p>Set up a private workspace for your hiring team.</p></div><Link href="/signup" className="btn btn-primary">Get started <ArrowRight size={15}/></Link></div></div></section>
    <footer className="container footer"><span className="brand" style={{fontSize:15}}><span className="brand-mark" style={{width:27,height:27,borderRadius:8,fontSize:17}}>✳</span>InclusiHire AI</span><span>AI-assisted decision support. Human review required.</span><span>© {new Date().getFullYear()} InclusiHire AI</span></footer>
  </main>;
}
