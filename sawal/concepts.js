// Chart Sawal: the 16 questions. Each has two outcomes (y = pattern works, n = trap) with its own made-up chart.
// Prices are abstract units around 100. engine.js turns them into rupee labels and candles.
// make(r) returns {pts, fix, cut, ...}: pts = [bar, price] path, fix = hand-set candles, cut = candles shown in the question.
(() => {
const j = (r, a) => (r() - .5) * 2 * a;
const mirror = d => ({ ...d, pts: d.pts.map(([i, p]) => [i, 200 - p]), fix: Object.fromEntries(Object.entries(d.fix || {}).map(([i, k]) => {
  const m = { ...k }; for (const q of ['o', 'c']) if (q in k) m[q] = 200 - k[q];
  if ('h' in k) m.l = 200 - k.h; if ('l' in k) m.h = 200 - k.l; return [i, m]; })) });

const C = [
{ id: 'support', day: 2, name: 'Support', q: ['Support tikega ya tootega?', 'Price phir support pe. Ab kya?', 'Yahan se uchhlega ya phislega?'], opt: ['Tikega', 'Tootega'],
  share: 'har support pe bharosa kar leta hai', tag: ['supportandresistance', 'priceaction'],
  y: { clue: 'Neeche gaya, upar band hua', why: 'Candle support ke neeche gayi, par close upar hua. Neeche ke price pe buyers mile.', rule: 'Support pe wick nahi, candle ka close dekho.',
    make: r => ({ pts: [[0, 107], [5, 101], [9, 106 + j(r, .8)], [14, 100.9], [18, 105.6 + j(r, .8)], [24, 101.1], [25, 102.3], [28, 104.5], [32, 107.5], [35, 110]], fix: { 25: { o: 101, l: 97.7, c: 102.3, h: 102.6, v: 1.9 } }, lo: [100, 0, 24], cut: 26, level: [100, 'Support'], key: [25, 25] }) },
  n: { clue: 'Har bounce pehle se chhota', why: 'Har baar bounce chhota hota gaya. Matlab buyers thak rahe the, phir level toot gaya.', rule: 'Bounce chhote hote jaayein to support kamzor hai.',
    make: r => ({ pts: [[0, 109], [4, 101], [8, 108 + j(r, .5)], [12, 100.9], [16, 105 + j(r, .4)], [20, 100.8], [23, 102.7], [25, 100.6], [26, 97.4], [30, 95], [32, 96.4], [35, 91]], fix: { 26: { v: 2.1 } }, lo: [100, 0, 25], cut: 26, level: [100, 'Support'], tl: ['h', [8, 16, 23]], key: [8, 23] }) } },

{ id: 'resistance', day: 3, name: 'Resistance', q: ['Yahan rukega ya nikal jayega?', 'Resistance phir saamne. Ab?', 'Is baar todega ya phir reject?'], opt: ['Phir reject', 'Nikal jayega'],
  share: 'resistance dekhte hi jaldbaazi karta hai', tag: ['supportandresistance', 'priceaction'],
  y: { clue: 'Lambi upar wali wick', why: 'Price level ke upar gaya, par wahan tika nahi. Lambi wick bani aur close wapas neeche hua.', rule: 'Level pe lambi upar wali wick = upar sellers baithe hain.',
    make: r => ({ pts: [[0, 92], [6, 99], [10, 94.5 + j(r, .6)], [15, 98.9], [19, 95 + j(r, .6)], [24, 98.8], [25, 97.6], [28, 95.3], [32, 92.5], [35, 89.5]], fix: { 25: { o: 98.9, h: 102.4, c: 97.6, l: 97.2, v: 1.7 } }, hi: [100, 0, 24], cut: 26, level: [100, 'Resistance'], key: [25, 25] }) },
  n: { clue: 'Har low pehle se upar', why: 'Level wahi tha, par har baar price kam gira. Buyers pehle se jaldi aa rahe the.', rule: 'Lows upar uthte jaayein to resistance pe dabav badhta hai.',
    make: r => ({ pts: [[0, 88], [4, 99], [8, 92 + j(r, .5)], [12, 99.1], [16, 95 + j(r, .4)], [20, 99.2], [23, 97.4], [25, 99.4], [26, 102.8], [29, 102], [32, 106], [35, 109]], fix: { 26: { v: 2.2 } }, hi: [100, 0, 25], cut: 26, level: [100, 'Resistance'], tl: ['l', [8, 16, 23]], key: [8, 23] }) } },

{ id: 'trend', day: 4, name: 'Trend', q: ['Trend chalu hai ya khatam?', 'Sirf aaram ya trend palat gaya?', 'Price gira. Trend toota kya?'], opt: ['Trend chalu', 'Trend khatam'],
  share: 'har red candle pe ghabra jaata hai', tag: ['trendanalysis', 'priceaction'],
  y: { clue: 'Naya low, pichle low se upar', why: 'Price gira, par pichle low ke upar hi ruk gaya. Uptrend ka dhaancha toota nahi.', rule: 'Jab tak naya low pichle low se upar hai, uptrend zinda hai.',
    make: r => ({ pts: [[0, 88], [5, 95 + j(r, .5)], [8, 92], [14, 101 + j(r, .6)], [17, 97.4], [22, 106 + j(r, .6)], [26, 101.4], [30, 106], [33, 110], [36, 113.5]], cut: 27, tl: ['l', [8, 17, 26]], key: [8, 26] }) },
  n: { clue: 'Pichla low toot gaya', why: 'Pehle high neeche bana, phir pichla low bhi toot gaya. Uptrend ka dhaancha khatam.', rule: 'Naya high chhota + pichla low toota = trend badal raha hai.',
    make: r => ({ pts: [[0, 88], [5, 96], [8, 92.5], [14, 104 + j(r, .5)], [18, 99.4], [22, 102.4 + j(r, .3)], [26, 97], [28, 98.7], [32, 94.5], [36, 90]], fix: { 26: { v: 1.8 } }, cut: 27, levelAt: ['l', 18, 'Pichla low'], key: [26, 26] }) } },

{ id: 'volume', day: 6, name: 'Volume', q: ['Is rally mein dum hai ya nahi?', 'Price upar. Volume kya bol raha?', 'Asli taakat ya khokhli rally?'], opt: ['Dum hai', 'Dum nahi'],
  share: 'sirf price dekhta hai, volume nahi', tag: ['volumeanalysis', 'priceaction'],
  y: { clue: 'Volume bhi badh raha hai', why: 'Price ke saath volume bhi badhta gaya. Matlab naye log lagataar jud rahe the.', rule: 'Price upar + volume upar = move ke peeche dum.',
    make: r => ({ pts: [[0, 89], [6, 93], [9, 91.8], [16, 97 + j(r, .4)], [19, 96], [24, 101], [26, 100], [30, 104.5], [34, 109]], vol: i => .55 + i * .062, cut: 25, key: [16, 24], keyVol: 1 }) },
  n: { clue: 'Volume ghat raha hai', why: 'Price upar gaya, par volume lagataar ghatta raha. Naye log aana band ho gaye the.', rule: 'Price upar + volume neeche = savdhaan ho jao.',
    make: r => ({ pts: [[0, 89], [6, 93], [9, 91.8], [16, 97 + j(r, .4)], [19, 96], [24, 101], [26, 99.4], [30, 95], [34, 91.5]], vol: i => i < 25 ? 1.95 - i * .06 : 1.1, cut: 25, key: [16, 24], keyVol: 1 }) } },

{ id: 'breakout', day: 7, name: 'Breakout vs Fakeout', short: 'Breakout', q: ['Asli breakout ya dhoka?', 'Level toot gaya. Bharosa karoge?', 'Ye breakout sach hai ya jaal?'], opt: ['Asli breakout', 'Dhoka hai'],
  share: 'har breakout pe kood padta hai', tag: ['breakout', 'fakebreakout'],
  y: { clue: 'Close upar, volume {x} guna', why: 'Candle level ke kaafi upar band hui, aur volume normal se {x} guna tha.', rule: 'Asli breakout = close upar + volume zyada.',
    make: r => ({ pts: [[0, 92], [5, 97.5], [8, 99], [12, 94.6 + j(r, .8)], [17, 99.1], [21, 95.6 + j(r, .7)], [25, 98.6], [26, 103.4], [28, 101.2], [31, 105], [34, 108], [36, 110.5]], fix: { 26: { o: 98.5, c: 103.4, h: 103.8, l: 98.2, v: 2.6 } }, hi: [100, 0, 25], cut: 27, level: [100, 'Resistance'], key: [26, 26], keyVol: 1, volx: 26 }) },
  n: { clue: 'Lambi wick, volume kam', why: 'Price upar gaya par tika nahi: lambi wick bani, aur volume normal se kam tha.', rule: 'Sirf wick upar gayi ho to use breakout mat maano.',
    make: r => ({ pts: [[0, 92], [5, 97.5], [8, 99], [12, 94.6 + j(r, .8)], [17, 99.1], [21, 95.6 + j(r, .7)], [25, 98.6], [26, 100.5], [28, 97.6], [31, 94.6], [34, 92], [36, 90.2]], fix: { 26: { o: 98.5, c: 100.5, h: 104, l: 98.2, v: .55 } }, hi: [100, 0, 25], cut: 27, level: [100, 'Resistance'], key: [26, 26], keyVol: 1, volx: 26 }) } },

{ id: 'doji', day: 8, name: 'Doji', q: ['Upar jaake doji bana. Ab kya?', 'Doji ke baad ye candle. Matlab?', 'Trend palta ya sirf saans li?'], opt: ['Palat raha hai', 'Trend chalu'],
  share: 'doji dekhte hi panic karta hai', tag: ['doji', 'candlestickpatterns'],
  y: { clue: 'Agli candle doji ke low ke neeche', why: 'Doji sirf confusion hai. Agli candle uske low ke neeche band hui, tab palatne ka sign mila.', rule: 'Doji akela kuch nahi bolta. Agli candle bolti hai.',
    make: r => ({ pts: [[0, 88], [9, 95 + j(r, .5)], [18, 101], [19, 101.05], [20, 98.2], [22, 97], [26, 94], [29, 90.5]], fix: { 18: { c: 101 }, 19: { o: 101, c: 101.08, h: 102.8, l: 99.5 }, 20: { o: 100.9, c: 98.2, h: 101.2, l: 97.8, v: 1.6 } }, cut: 21, key: [19, 20] }) },
  n: { clue: 'Agli candle doji ke high ke upar', why: 'Doji ke baad agli candle uske high ke upar band hui. Matlab trend ne bas saans li thi.', rule: 'Doji akela kuch nahi bolta. Agli candle bolti hai.',
    make: r => ({ pts: [[0, 88], [9, 95 + j(r, .5)], [18, 101], [19, 101.05], [20, 103.8], [22, 103], [26, 107], [29, 110.5]], fix: { 18: { c: 101 }, 19: { o: 101, c: 101.08, h: 102.8, l: 99.5 }, 20: { o: 101.1, c: 103.8, h: 104.2, l: 100.8, v: 1.6 } }, cut: 21, key: [19, 20] }) } },

{ id: 'hammer', day: 9, name: 'Hammer', q: ['Hammer bana. Kaam karega?', 'Har hammer pe bharosa? Ye dekho', 'Ye hammer asli hai ya khokhla?'], opt: ['Kaam karega', 'Fail hoga'],
  share: 'har hammer ko bottom maan leta hai', tag: ['hammercandle', 'candlestickpatterns'],
  y: { clue: 'Support ke upar bana hammer', why: 'Hammer usi level pe bana jahan se price pehle bhi palta tha. Volume bhi zyada tha.', rule: 'Hammer + support = dhyan do. Akela hammer kaafi nahi.',
    make: r => ({ pts: [[0, 97], [4, 91], [10, 99.5 + j(r, .6)], [17, 92.6], [19, 91.3], [20, 92.2], [23, 95], [26, 98], [29, 102]], fix: { 20: { o: 91.4, l: 87.4, c: 92.2, h: 92.4, v: 1.9 } }, lo: [90, 0, 19], cut: 21, level: [90, 'Support'], key: [20, 20] }) },
  n: { clue: 'Neeche koi support nahi', why: 'Price lagataar gir raha tha aur hammer beech raaste mein bana. Wahan koi purana support nahi tha.', rule: 'Hammer kahan bana, ye uske shape se zyada zaroori hai.',
    make: r => ({ pts: [[0, 108], [6, 102.5], [8, 103.4], [13, 97], [15, 97.6 + j(r, .3)], [19, 91.4], [20, 92], [22, 88.5], [26, 85], [29, 82]], fix: { 20: { o: 91.5, l: 87.9, c: 92.1, h: 92.4, v: .8 } }, cut: 21, key: [20, 20] }) } },

{ id: 'engulf', day: 10, name: 'Engulfing', q: ['Badi red candle ne sab kha liya. Ab?', 'Bearish engulfing. Asar hoga?', 'Ek candle ne game badla ya nahi?'], opt: ['Neeche palta', 'Kuch nahi badla'],
  share: 'ek red candle dekh ke dar jaata hai', tag: ['engulfingcandle', 'candlestickpatterns'],
  y: { clue: 'Resistance pe bani, volume {x} guna', why: 'Ye candle uptrend ke baad resistance pe bani, aur volume normal se {x} guna tha.', rule: 'Engulfing ki taakat uski jagah se aati hai.',
    make: r => ({ pts: [[0, 93], [5, 99.1], [10, 93.4 + j(r, .5)], [18, 98.8], [19, 99.7], [20, 95.7], [22, 95], [26, 91.5], [29, 88]], fix: { 19: { o: 98.9, c: 99.6, h: 99.9, l: 98.6, v: .8 }, 20: { o: 99.85, c: 95.6, h: 100, l: 95.2, v: 2.3 } }, hi: [100, 0, 19], cut: 21, level: [100, 'Resistance'], key: [19, 20], volx: 20 }) },
  n: { clue: 'Sideways ke beech bani', why: 'Price pehle se sideways tha. Beech range mein bani engulfing ka khaas matlab nahi hota.', rule: 'Sideways market mein candle pattern aksar shor hote hain.',
    make: r => ({ pts: [[0, 96], [4, 97.6], [8, 94.8], [12, 97.4 + j(r, .2)], [16, 95], [18, 96.1], [19, 96.7], [20, 94.9], [23, 96.9], [26, 95.2], [29, 97.2]], fix: { 19: { o: 96.1, c: 96.7, h: 97, l: 95.8 }, 20: { o: 96.9, c: 94.9, h: 97.2, l: 94.6, v: .7 } }, cut: 21, key: [19, 20] }) } },

{ id: 'inside', day: 11, name: 'Inside Bar', q: ['Chhoti candle badi ke andar. Kidhar?', 'Market chup hai. Ab kidhar niklega?', 'Inside bar bana. Upar ya neeche?'], opt: ['Upar', 'Neeche'],
  share: 'inside bar ko ignore kar deta hai', tag: ['insidebar', 'candlestickpatterns'],
  y: { clue: 'Pehle se uptrend tha', why: 'Inside bar uptrend ke beech bana tha. Aksar price usi taraf nikalta hai jidhar pehle ja raha tha.', rule: 'Inside bar se pehle ka trend dekho.',
    make: r => ({ pts: [[0, 88], [7, 94 + j(r, .5)], [9, 92.8], [18, 99], [19, 102.4], [20, 101], [21, 103.8], [25, 107], [29, 110.5]], fix: { 18: { c: 99 }, 19: { o: 99, c: 102.4, h: 103, l: 98.6, v: 1.7 }, 20: { o: 101.9, c: 101, h: 102.3, l: 100.3, v: .5 }, 21: { v: 1.7 } }, cut: 21, key: [19, 20] }) },
  n: { clue: 'Pehle se downtrend tha', why: 'Inside bar downtrend ke beech bana tha. Aksar price usi taraf nikalta hai jidhar pehle ja raha tha.', rule: 'Inside bar se pehle ka trend dekho.',
    make: r => mirror({ pts: [[0, 88], [7, 94 + j(r, .5)], [9, 92.8], [18, 99], [19, 102.4], [20, 101], [21, 103.8], [25, 107], [29, 110.5]], fix: { 18: { c: 99 }, 19: { o: 99, c: 102.4, h: 103, l: 98.6, v: 1.7 }, 20: { o: 101.9, c: 101, h: 102.3, l: 100.3, v: .5 }, 21: { v: 1.7 } }, cut: 21, key: [19, 20] }) } },

{ id: 'double', day: 12, name: 'Double Top', q: ['Double top pakka hua ya nahi?', 'M ban gaya. Kya ye kaafi hai?', 'Double top dikha. Bharosa karein?'], opt: ['Pakka ho gaya', 'Abhi pakka nahi'],
  share: 'M dikhte hi double top bol deta hai', tag: ['doubletop', 'chartpatterns'],
  y: { clue: 'Neckline ke neeche close', why: 'Do baar same jagah se palta, aur ab candle neckline ke neeche band hui. Pattern tabhi pakka hota hai.', rule: 'Double top neckline tootne pe pakka hota hai, usse pehle nahi.',
    make: r => ({ pts: [[0, 90], [8, 99.3], [13, 95.4], [19, 99.2], [24, 95.9], [25, 93.2], [27, 94.3], [30, 90.5], [34, 86.5]], fix: { 25: { o: 95.8, c: 93.2, h: 96, l: 92.8, v: 1.9 } }, hi: [100, 0, 25], lo: [95, 7, 24], cut: 26, level: [95, 'Neckline'], marks: [[8, 'Top 1'], [19, 'Top 2']], key: [25, 25] }) },
  n: { clue: 'Neckline abhi tooti nahi', why: 'Do top dikhe, par price neckline ke upar hi raha. Pattern pakka hua hi nahi tha.', rule: 'Double top neckline tootne pe pakka hota hai, usse pehle nahi.',
    make: r => ({ pts: [[0, 90], [8, 99.3], [13, 95.4], [19, 99.2], [23, 96.6 + j(r, .2)], [25, 97.4], [28, 99.2], [30, 102.8], [34, 106]], fix: { 30: { v: 2.1 } }, hi: [100, 0, 25], lo: [95, 7, 25], cut: 26, level: [95, 'Neckline'], marks: [[8, 'Top 1'], [19, 'Top 2']], key: [22, 25] }) } },

{ id: 'hs', day: 13, name: 'Head and Shoulders', short: 'Head Shoulders', q: ['Head and Shoulders pakka hua?', 'Sar aur kandhe dikhe. Ab kya?', 'Pattern poora hai ya adhoora?'], opt: ['Pakka ho gaya', 'Abhi adhoora'],
  share: 'pattern poora hone se pehle hi maan leta hai', tag: ['headandshoulders', 'chartpatterns'],
  y: { clue: 'Neckline ke neeche close', why: 'Doosra kandha chhota bana aur candle neckline ke neeche band hui. Ab pattern poora hua.', rule: 'Neckline tootne tak Head and Shoulders adhoora hai.',
    make: r => ({ pts: [[0, 89], [6, 97.5], [9, 93.8], [14, 102.4 + j(r, .4)], [19, 93.9], [23, 97.3], [26, 94.2], [27, 91.6], [29, 92.7], [33, 88.5], [36, 85]], fix: { 27: { o: 94.1, c: 91.6, h: 94.3, l: 91.2, v: 1.9 } }, lo: [93.3, 6, 26], cut: 28, level: [93.3, 'Neckline'], marks: [[6, 'Kandha'], [14, 'Sar'], [23, 'Kandha']], key: [27, 27] }) },
  n: { clue: 'Neckline abhi tooti nahi', why: 'Shape ban raha tha, par neckline tooti hi nahi. Price wapas upar nikal gaya.', rule: 'Neckline tootne tak Head and Shoulders adhoora hai.',
    make: r => ({ pts: [[0, 89], [6, 97.5], [9, 93.8], [14, 102.4 + j(r, .4)], [19, 93.9], [23, 97.3], [26, 95.2], [27, 95.9], [30, 99.5], [33, 103], [36, 106]], fix: { 30: { v: 1.9 } }, lo: [93.3, 6, 27], cut: 28, level: [93.3, 'Neckline'], marks: [[6, 'Kandha'], [14, 'Sar'], [23, 'Kandha']], key: [24, 27] }) } },

{ id: 'flag', day: 14, name: 'Triangle aur Flag', short: 'Flag', q: ['Tez rally ke baad aaram. Phir?', 'Ye flag hai ya trend khatam?', 'Rally ruki. Aage chalegi ya palat?'], opt: ['Aage chalegi', 'Palat jayegi'],
  share: 'har rukne ko girna samajh leta hai', tag: ['flagpattern', 'chartpatterns'],
  y: { clue: 'Sirf {x}% wapas, volume kam', why: 'Rally ka sirf {x}% wapas gaya aur volume bhi thanda ho gaya. Yahi healthy flag hota hai.', rule: 'Chhota pullback + kam volume = aaram, palatna nahi.',
    make: r => ({ pts: [[0, 88], [4, 88.8], [10, 100], [15, 97.3 + j(r, .3)], [16, 98.2], [18, 97.2], [19, 100.6], [23, 105], [26, 109]], vol: i => i > 4 && i <= 10 ? 1.7 : i > 10 && i < 19 ? .5 : 1, fix: { 19: { v: 2 } }, noise: .7, cut: 19, key: [11, 18], retr: [4, 10] }) },
  n: { clue: '{x}% move wapas, volume zyada', why: 'Rally ka {x}% move wapas chala gaya, aur girte hue volume badh raha tha. Ye aaram nahi tha.', rule: 'Aadhe se zyada move wapas gaya to flag mat maano.',
    make: r => ({ pts: [[0, 88], [4, 88.8], [10, 100], [14, 95.6 + j(r, .3)], [15, 96], [18, 92.3], [19, 93.4], [23, 88.6], [26, 85]], vol: i => i > 4 && i <= 10 ? 1.3 : i > 10 && i < 19 ? 1 + (i - 10) * .12 : 1.3, noise: .7, cut: 19, key: [11, 18], retr: [4, 10] }) } },

{ id: 'ma', day: 15, name: 'Moving Average', q: ['Moving average sambhalega ya nahi?', 'Price MA pe aaya. Ab kya?', '20 MA pe bounce hoga ya tootega?'], opt: ['MA sambhalega', 'MA tootega'],
  share: 'moving average ko jaadu ki line samajhta hai', tag: ['movingaverage', 'technicalanalysis'],
  y: { clue: 'MA khud upar ja rahi hai', why: 'MA upar ki taraf jhuki thi, aur candle use chhoo kar upar band hui.', rule: 'MA ka jhukaav dekho. Upar jhuki MA hi saath deti hai.',
    make: r => ({ off: 20, ma: [20], pts: [[0, 76], [20, 89], [27, 96 + j(r, .5)], [31, 94.2], [38, 103 + j(r, .5)], [44, 100], [45, 101.6], [48, 104.5], [52, 109], [55, 112]], noise: .8, touchMA: 45, cut: 46, key: [45, 45] }) },
  n: { clue: 'MA leti hui hai, seedhi', why: 'MA bilkul seedhi thi aur price use baar baar kaat raha tha. Aisi MA koi sahara nahi deti.', rule: 'Seedhi MA = sideways market. Wahan MA ka matlab kam hai.',
    make: r => ({ off: 20, ma: [20], pts: [[0, 97], [5, 94.6], [11, 98.4], [17, 94.7], [23, 98.3 + j(r, .2)], [29, 94.6], [35, 98.6 + j(r, .2)], [41, 95], [44, 98], [45, 97], [47, 94.6], [51, 92.4], [55, 89.6]], noise: .7, cut: 46, key: [36, 45] }) } },

{ id: 'cross', day: 16, name: 'EMA Crossover', q: ['EMA cross hua. Sahi signal ya jhootha?', '9 EMA upar nikli. Bharosa karein?', 'Crossover dikha. Par asli hai?'], opt: ['Sahi signal', 'Jhootha signal'],
  share: 'har crossover pe bharosa karta hai', tag: ['emacrossover', 'technicalanalysis'],
  y: { clue: 'Range se bahar nikla, phir cross', why: 'Price pehle range se bahar nikla, tab cross hua. Isliye ye cross trend ke saath tha.', rule: 'Crossover trend mein kaam karta hai, sideways mein nahi.',
    make: r => ({ off: 25, ma: [9, 21], ema: 1, pts: [[0, 102], [16, 94], [25, 91.5], [29, 92.4], [33, 90.8 + j(r, .2)], [38, 91.8], [41, 91], [45, 95.4], [48, 95], [52, 100], [55, 104]], noise: .7, crossCut: [38, 46], want: 'one', cut: 46, key: [42, 45] }) },
  n: { clue: 'Sideways mein cross no. {x}', why: 'Itni hi der mein ye cross number {x} tha. Sideways market mein EMA baar baar cross karti rehti hai.', rule: 'Crossover trend mein kaam karta hai, sideways mein nahi.',
    make: r => ({ off: 25, ma: [9, 21], ema: 1, pts: [[0, 95], [6, 97.6], [13, 93.4], [20, 97.8], [27, 93.2], [33, 98 + j(r, .3)], [39, 93.2], [45, 97.4], [47, 96.2], [51, 92.6], [55, 90.5]], noise: .6, want: 'many', cut: 46, key: [27, 45] }) } },

{ id: 'rsi', day: 17, name: 'RSI', q: ['Price naya high. RSI kya bol raha?', 'RSI ne pehle hi bata diya tha?', 'Upar toh gaya. Par dum bacha hai?'], opt: ['Thak gaya hai', 'Dum baaki hai'],
  share: 'RSI ko sirf 70 aur 30 samajhta hai', tag: ['rsi', 'technicalanalysis'],
  y: { clue: 'Price upar, RSI neeche', why: 'Price ne naya high banaya, par RSI ka high pehle se neeche tha. Raftaar ghat rahi thi.', rule: 'Price upar + RSI neeche = divergence. Savdhaan ho jao.',
    make: r => ({ off: 16, rsi: 1, pts: [[0, 91], [8, 90], [16, 90.5], [23, 99.6], [28, 95.4], [32, 98], [35, 96.8], [41, 101.4], [43, 99], [47, 94.5], [51, 91]], noise: .8, cut: 42, peaks: [23, 41], want: 'div', key: [23, 41] }) },
  n: { clue: 'Price bhi upar, RSI bhi upar', why: 'Price aur RSI dono ne naya high banaya. Raftaar price ke saath thi.', rule: 'Dono saath upar jaayein to move mein dum baaki hai.',
    make: r => ({ off: 16, rsi: 1, pts: [[0, 90], [6, 92], [12, 90], [16, 91], [20, 93], [22, 92.4], [26, 96.2], [32, 93.4], [41, 103.5], [43, 102.6], [47, 107], [51, 111]], noise: .9, cut: 42, peaks: [26, 41], want: 'ok', key: [26, 41] }) } },

{ id: 'gap', day: 21, name: 'Gap Up', q: ['Gap up khula. Bharega ya bhagega?', 'Itna bada gap. Ab kya hoga?', 'Ye gap tikega ya bhar jayega?'], opt: ['Gap bharega', 'Gap nahi bharega'],
  share: 'gap up dekh ke pehle minute mein kood jaata hai', tag: ['gapup', 'priceaction'],
  y: { clue: 'Khulte hi neeche, volume kam', why: 'Gap up khula par candle red bani aur volume kam tha. Upar tikne wala koi nahi tha.', rule: 'Gap ke baad pehli candle aur volume dekho.',
    make: r => ({ pts: [[0, 92], [7, 96.8 + j(r, .3)], [12, 94], [18, 97], [19, 100.2], [21, 98.2], [23, 96.6], [26, 95.4], [28, 93.4]], fix: { 19: { o: 102.4, c: 100.3, h: 102.8, l: 100, v: .6 } }, hi: [98, 0, 18], cut: 20, gap: 19, key: [19, 19], keyVol: 1 }) },
  n: { clue: 'Upar band hui, volume {x} guna', why: 'Gap ke baad candle aur upar band hui, aur volume normal se {x} guna tha. Log saath aa rahe the.', rule: 'Gap ke baad pehli candle aur volume dekho.',
    make: r => ({ pts: [[0, 92], [7, 96.8 + j(r, .3)], [12, 94], [18, 97], [19, 103.8], [21, 103.2], [23, 105.6], [26, 108], [28, 110.5]], fix: { 19: { o: 101.2, c: 103.8, h: 104.1, l: 100.9, v: 2.5 } }, hi: [98, 0, 18], cut: 20, gap: 19, key: [19, 19], keyVol: 1, volx: 19 }) } }
];
(typeof window !== 'undefined' ? window : globalThis).CONCEPTS = C;
})();
