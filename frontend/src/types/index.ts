export type Language='en-IN'|'hi-IN'|'bn-IN'|'ml-IN'|'ta-IN';
export type Page='home'|'record'|'ledger'|'assistant'|'grievance';
export interface Employer {id:number;name:string;aliases:string[];location:string;earned_paise:number;received_paise:number;outstanding_paise:number;credit_paise:number}
export interface Work {id:number;employer_id:number;employer_name:string;work_date:string;hours:string|null;wage_type:string;rate_paise:number;quantity:string;agreed_wage_paise:number;allocated_paise:number;outstanding_paise:number;notes:string;version:number}
export interface Payment {id:number;employer_id:number;employer_name:string;payment_date:string;amount_paise:number;credit_paise:number;payment_type:string;version:number}
export interface Dashboard {worker:{name:string;preferred_language:Language;location:string};employers:Employer[];work_entries:Work[];payments:Payment[];totals:{earned_paise:number;received_paise:number;outstanding_paise:number;credit_paise:number;days_worked:number}}
export interface Extraction {intent:string;employer:string|null;employer_id:number|null;date:string|null;hours:number|null;wage_type:'daily'|'hourly'|'piece_rate'|null;rate:number|null;quantity:number|null;payment_received:number|null;amount:number|null;payment_type:string;period_start:string|null;period_end:string|null;target_language:Language|null;clarification:string[];source:string;warning:string|null}
export interface Capabilities {sarvam_configured:boolean;gemini_configured:boolean;extraction:string;speech:string;demo_reset:boolean}
export interface QueueItem {id:string;kind:'work'|'payment';payload:Record<string,unknown>;status:'pending synchronisation'|'failed'|'synchronised';error?:string}
