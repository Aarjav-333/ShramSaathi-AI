import {openDB} from 'idb';
import type {Dashboard,QueueItem} from '../types';
import {api} from './api';
const db=()=>openDB('shramsaathi-demo',1,{upgrade(db){db.createObjectStore('queue',{keyPath:'id'});db.createObjectStore('cache');}});
export async function cacheDashboard(data:Dashboard){await(await db()).put('cache',data,'dashboard');}
export async function cachedDashboard():Promise<Dashboard|undefined>{return(await db()).get('cache','dashboard');}
export async function queue(item:QueueItem){await(await db()).put('queue',item);}
export async function queued():Promise<QueueItem[]>{return(await db()).getAll('queue');}
export async function clearLocal(){const d=await db();await d.clear('queue');await d.clear('cache');}
let syncing=false;
export async function syncQueue(){
 if(syncing||!navigator.onLine)return;
 syncing=true;
 try{
  const items=(await queued()).filter(i=>i.status!=='synchronised');
  if(!items.length)return;
  const result=await api('/sync',{items:items.slice(0,50)});
  for(const r of result.results){const item=items.find(i=>i.id===r.client_generated_id);if(item)await queue({...item,status:r.status,error:r.error});}
 }finally{syncing=false;}
}
