"use client";
import { useState, type FormEvent } from "react";
import Link from "next/link";
import { ArrowLeft, ArrowRight } from "lucide-react";
import { createClient } from "@/lib/supabase/client";

export function AuthForm({mode}:{mode:"login"|"signup"}) {
  const [email,setEmail]=useState(""); const [password,setPassword]=useState(""); const [confirm,setConfirm]=useState("");
  const [busy,setBusy]=useState(false); const [error,setError]=useState(""); const [message,setMessage]=useState("");
  async function submit(event:FormEvent<HTMLFormElement>) {
    event.preventDefault(); setError(""); setMessage("");
    if(mode==="signup" && password!==confirm){setError("The passwords do not match.");return;}
    if(password.length<8){setError("Use a password with at least 8 characters.");return;}
    setBusy(true);
    try {
      const supabase=createClient();
      if(mode==="login") {
        const {error:authError}=await supabase.auth.signInWithPassword({email:email.trim(),password});
        if(authError) throw authError;
        window.location.assign("/dashboard");
      } else {
        const {data,error:authError}=await supabase.auth.signUp({email:email.trim(),password,options:{emailRedirectTo:window.location.origin+"/auth/callback?next=/dashboard"}});
        if(authError) throw authError;
        if(data.session) window.location.assign("/dashboard");
        else setMessage("Account created. Check your email for the confirmation link, then sign in.");
      }
    } catch(err) {setError(err instanceof Error?err.message:"We couldn't complete that request. Please try again.");}
    finally {setBusy(false);}
  }
  return <main className="auth-shell"><section className="auth-card">
    <Link href="/" className="brand"><span className="brand-mark">✳</span>InclusiHire <span style={{color:"#087f82"}}>AI</span></Link>
    <h1>{mode==="login"?"Welcome back.":"Create your account."}</h1>
    <p className="sub">{mode==="login"?"Sign in to continue to your company's hiring workspace.":"Start with your work email. You can set up your company workspace next."}</p>
    <form onSubmit={submit}>
      <div className="field"><label htmlFor="email">WORK EMAIL</label><input id="email" type="email" autoComplete="email" required value={email} onChange={e=>setEmail(e.target.value)} placeholder="you@company.com"/></div>
      <div className="field"><label htmlFor="password">PASSWORD</label><input id="password" type="password" autoComplete={mode==="login"?"current-password":"new-password"} minLength={8} required value={password} onChange={e=>setPassword(e.target.value)} placeholder="At least 8 characters"/></div>
      {mode==="signup"&&<div className="field"><label htmlFor="confirm">CONFIRM PASSWORD</label><input id="confirm" type="password" autoComplete="new-password" minLength={8} required value={confirm} onChange={e=>setConfirm(e.target.value)} placeholder="Enter your password again"/></div>}
      {error&&<div className="error" role="alert">{error}</div>}{message&&<div className="success" role="status">{message}</div>}
      <button className="btn btn-primary auth-submit" type="submit" disabled={busy}>{busy?"Please wait…":mode==="login"?"Sign in":"Create account"} <ArrowRight size={15}/></button>
    </form>
    <p className="auth-note">{mode==="login"?"New to InclusiHire? ":"Already have an account? "}<Link href={mode==="login"?"/signup":"/login"} style={{color:"#087f82",fontWeight:800}}>{mode==="login"?"Create an account":"Sign in"}</Link></p>
    <p className="auth-note">Company data is protected by database access policies. AI outputs require human review.</p>
    <Link href="/" style={{display:"inline-flex",alignItems:"center",gap:6,marginTop:14,color:"#83919a",fontSize:11}}><ArrowLeft size={12}/> Back to home</Link>
  </section></main>;
}
