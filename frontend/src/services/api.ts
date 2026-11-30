export async function api<T=any>(path:string,body?:unknown,method?:string):Promise<T>{
 const response=await fetch('/api'+path,{method:method||(body?'POST':'GET'),headers:body?{'Content-Type':'application/json'}:undefined,body:body?JSON.stringify(body):undefined,signal:AbortSignal.timeout(45000)});
 if(!response.ok){const data=await response.json().catch(()=>({}));throw new Error(data.error?.message||`Request failed (${response.status}). Please retry.`);}
 return response.json();
}
