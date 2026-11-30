export const money=(paise:number)=>new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:paise%100?2:0}).format(paise/100);
export function toPaise(value:string):number {
 if(!/^\d+(\.\d{1,2})?$/.test(value))throw new Error('Enter a non-negative amount with up to two decimal places.');
 const [rupees,fraction='']=value.split('.');
 const paise=Number(rupees)*100+Number(fraction.padEnd(2,'0'));
 if(!Number.isSafeInteger(paise)||paise>100000000)throw new Error('Amount is too large.');
 return paise;
}
export const localDate=()=>new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Kolkata',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
