// Only completed, exact commands can authorize a financial change.
export function confirmationCommand(text:string,final:boolean):'confirm'|'cancel'|null{
 if(!final)return null;
 const command=text.toLowerCase().replace(/[.!।]/g,'').trim();
 if(['confirm','save','yes','हाँ','हां','हाँ सेव करें','হ্যাঁ','সেভ করুন','അതെ','സേവ്','ஆம்','சேமி'].includes(command))return 'confirm';
 if(['cancel','रद्द','বাতিল','റദ്ദാക്കുക','ரத்து'].includes(command))return 'cancel';
 return null;
}
