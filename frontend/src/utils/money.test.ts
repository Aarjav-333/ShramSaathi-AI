import {describe,it,expect} from 'vitest';
import {toPaise,money} from './money';
describe('money input',()=>{
 it('uses exact paise',()=>{expect(toPaise('900')).toBe(90000);expect(toPaise('0.29')).toBe(29);expect(toPaise('12.5')).toBe(1250);});
 it('rejects negative, invalid and excess precision',()=>{for(const value of ['-5','1.001','NaN','','1e5'])expect(()=>toPaise(value)).toThrow();});
 it('formats INR',()=>expect(money(120000)).toContain('1,200'));
});
