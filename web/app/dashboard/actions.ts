"use server";
import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase/server";

export async function createWorkspace(formData:FormData) {
  const name=String(formData.get("company_name")||"").trim();
  if(name.length<2||name.length>160) redirect("/dashboard?error=company-name");
  const supabase=await createClient();
  const {data:{user}}=await supabase.auth.getUser();
  if(!user) redirect("/login");
  const {data:company,error:companyError}=await supabase.from("companies").insert({name,owner_user_id:user.id}).select("id").single();
  if(companyError||!company) redirect("/dashboard?error=workspace-create");
  const {error:membershipError}=await supabase.from("memberships").insert({company_id:company.id,user_id:user.id,role:"company_admin"});
  if(membershipError) {
    await supabase.from("companies").delete().eq("id",company.id);
    redirect("/dashboard?error=workspace-create");
  }
  revalidatePath("/dashboard");
  redirect("/dashboard");
}
export async function signOut() {
  const supabase=await createClient();
  await supabase.auth.signOut();
  redirect("/login");
}
