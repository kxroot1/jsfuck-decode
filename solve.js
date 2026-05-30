const fs = require('fs');
const path = require('path');

const filePath = path.join(__dirname, 'code.txt');
let jsfuckCode = fs.readFileSync(filePath, 'utf8').trim();

// تنظيف
jsfuckCode = jsfuckCode.replace(/<script>/i, "").replace(/<\/script>/i, "");

console.log("[+] Intercepting the JS Engine Core...");

let finalPayload = "NOTHING_CAPTURED";

// خطف الـ eval العالمية
const originalEval = global.eval;
global.eval = function(code) {
    if (typeof code === 'string' && code.length > 5) {
        finalPayload = code;
        fs.writeFileSync(path.join(__dirname, 'output.txt'), code, 'utf8');
        console.log("[+] SUCCESS: Captured from eval() hook!");
        process.exit(0);
    }
    return originalEval(code);
};

// خطف الـ Function constructor لي كيبني كود جديد
const originalFunction = global.Function;
global.Function = function(...args) {
    const code = args[args.length - 1];
    if (typeof code === 'string' && code.length > 5 && !code.includes('return this')) {
        finalPayload = code;
        fs.writeFileSync(path.join(__dirname, 'output.txt'), code, 'utf8');
        console.log("[+] SUCCESS: Captured from Function() hook!");
        process.exit(0);
    }
    return originalFunction(...args);
};
global.Function.prototype = originalFunction.prototype;

// حقن بيئة متصفح وهمية كاملة باش ما يوقفش الكود ف الطريق
global.window = global;
global.self = global;
global.document = {
    createElement: () => ({}),
    getElementsByTagName: () => [{}],
    getElementById: () => ({})
};
global.location = { href: "http://localhost/", hash: "", search: "" };

try {
    // إجبار الكود على التنفيذ الكامل باش يطيح ف المصيدة لداخل
    originalEval(jsfuckCode);
} catch (e) {
    // يلا كراشا الكود بسب شي حاجة ناقصة، غانشوفو واش قدرنا نقنصو شي حاجة قبل الكراش
    if (finalPayload === "NOTHING_CAPTURED") {
        try {
            // كخطة بديلة جرب تفكو كـ دالة تلقائية
            const res = originalFunction("return " + jsfuckCode)();
            if (res) {
                fs.writeFileSync(path.join(__dirname, 'output.txt'), res.toString(), 'utf8');
                console.log("[+] SUCCESS: Captured from fallback string conversion.");
                process.exit(0);
            }
        } catch(inner) {
            console.error("[-] Engine crashed and hook missed: ", e.message);
        }
    }
}

if (finalPayload === "NOTHING_CAPTURED") {
    console.log("[-] Code executed but nothing passed through hooks. Check output.txt anyway.");
    fs.writeFileSync(path.join(__dirname, 'output.txt'), "STILL_UNDEFINED", 'utf8');
}