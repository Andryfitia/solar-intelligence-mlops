const API_BASE=(import.meta.env.VITE_API_BASE_URL||'').replace(/\/+$/,'');
export function apiUrl(path:string):string{return API_BASE+path;}
export async function api<T>(path:string,init?:RequestInit):Promise<T>{
 const response=await fetch(apiUrl(path),init);
 if(!response.ok){let message=`Request failed (${response.status})`;try{const data=await response.json();message=typeof data.detail==='string'?data.detail:message;}catch{}throw new Error(message);}
 return response.json() as Promise<T>;
}
