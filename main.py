#!/usr/bin/env python3

import sys
import re

class JSUnfuckIt(object):
    USE_CHAR_CODE = "USE_CHAR_CODE"
    MIN, MAX = 32, 126

    SIMPLE = {
        'false':      '![]',
        'true':       '!![]',
        'undefined':  '[][[]]',
        'NaN':        '+[![]]',
        'Infinity':   ('+(+!+[]+(!+[]+[])[!+[]+!+[]+!+[]]+[+'
                       '!+[]]+[+[]]+[+[]]+[+[]])')
    }

    CONSTRUCTORS = {
        'Array':    '[]',
        'Number':   '(+[])',
        'String':   '([]+[])',
        'Boolean':  '(![])',
        'Function': '[]["fill"]',
        'RegExp':   'Function("return/"+false+"/")()'
    }

    MAPPING = {
        'a':   '(false+"")[1]',
        'b':   '([]["entries"]()+"")[2]',
        'c':   '([]["fill"]+"")[3]',
        'd':   '(undefined+"")[2]',
        'e':   '(true+"")[3]',
        'f':   '(false+"")[0]',
        'g':   '(false+[0]+String)[20]',
        'h':   '(+(101))["to"+String["name"]](21)[1]',
        'i':   '([false]+undefined)[10]',
        'j':   '([]["entries"]()+"")[3]',
        'k':   '(+(20))["to"+String["name"]](21)',
        'l':   '(false+"")[2]',
        'm':   '(Number+"")[11]',
        'n':   '(undefined+"")[1]',
        'o':   '(true+[]["fill"])[10]',
        'p':   '(+(211))["to"+String["name"]](31)[1]',
        'q':   '(+(212))["to"+String["name"]](31)[1]',
        'r':   '(true+"")[1]',
        's':   '(false+"")[3]',
        't':   '(true+"")[0]',
        'u':   '(undefined+"")[0]',
        'v':   '(+(31))["to"+String["name"]](32)',
        'w':   '(+(32))["to"+String["name"]](33)',
        'x':   '(+(101))["to"+String["name"]](34)[1]',
        'y':   '(NaN+[Infinity])[10]',
        'z':   '(+(35))["to"+String["name"]](36)',

        'A':   '(+[]+Array)[10]',
        'B':   '(+[]+Boolean)[10]',
        'C':   'Function("return escape")()(("")["italics"]())[2]',
        'D':   'Function("return escape")()([]["fill"])["slice"]("-1")',
        'E':   '(RegExp+"")[12]',
        'F':   '(+[]+Function)[10]',
        'G':   '(false+Function("return Date")()())[30]',
        'H':   USE_CHAR_CODE,
        'I':   '(Infinity+"")[0]',
        'J':   USE_CHAR_CODE,
        'K':   USE_CHAR_CODE,
        'L':   USE_CHAR_CODE,
        'M':   '(true+Function("return Date")()())[30]',
        'N':   '(NaN+"")[0]',
        'O':   '(NaN+Function("return{}")())[11]',
        'P':   USE_CHAR_CODE,
        'Q':   USE_CHAR_CODE,
        'R':   '(+[]+RegExp)[10]',
        'S':   '(+[]+String)[10]',
        'T':   '(NaN+Function("return Date")()())[30]',
        'U':   ('(NaN+Function("return{}")()["to"+String'
                '["name"]]["call"]())[11]'),
        'V':   USE_CHAR_CODE,
        'W':   USE_CHAR_CODE,
        'X':   USE_CHAR_CODE,
        'Y':   USE_CHAR_CODE,
        'Z':   USE_CHAR_CODE,

        ' ':   '(NaN+[]["fill"])[11]',
        '!':   USE_CHAR_CODE,
        '"':   '("")["fontcolor"]()[12]',
        '#':   USE_CHAR_CODE,
        '$':   USE_CHAR_CODE,
        '%':   'Function("return escape")()([]["fill"])[21]',
        '&':   '("")["link"](0+")[10]',
        '\'':  USE_CHAR_CODE,
        '(':   '(undefined+[]["fill"])[22]',
        ')':   '([0]+false+[]["fill"])[20]',
        '*':   USE_CHAR_CODE,
        '+':   ('(+(+!+[]+(!+[]+[])[!+[]+!+[]+!+[]]'
                '+[+!+[]]+[+[]]+[+[]])+[])[2]'),
        ',':   '([]["slice"]["call"](false+"")+"")[1]',
        '-':   '(+(.+[0000000001])+"")[2]',
        '.':   ('(+(+!+[]+[+!+[]]+(!![]+[])[!+[]+!+[]+!+[]]+[!+'
                '[]+!+[]]+[+[]])+[])[+!+[]]'),
        '/':   '(false+[0])["italics"]()[10]',
        ':':   '(RegExp()+"")[3]',
        ';':   '("")["link"](")[14]',
        '<':   '("")["italics"]()[0]',
        '=':   '("")["fontcolor"]()[11]',
        '>':   '("")["italics"]()[2]',
        '?':   '(RegExp()+"")[2]',
        '@':   USE_CHAR_CODE,
        '[':   '([]["entries"]()+"")[0]',
        '\\':  USE_CHAR_CODE,
        ']':   '([]["entries"]()+"")[22]',
        '^':   USE_CHAR_CODE,
        '_':   USE_CHAR_CODE,
        '`':   USE_CHAR_CODE,
        '{':   '(true+[]["fill"])[20]',
        '|':   USE_CHAR_CODE,
        '}':   '([]["fill"]+"")["slice"]("-1")',
        '~':   USE_CHAR_CODE
    }

    GLOBAL = 'Function("return this")()'

    def __init__(self, js=None):
        self.js = js if js else ""
        self.__fillMissingDigits()
        self.__fillMissingChars()
        self.__replaceMap()
        self.__replaceStrings()

    def decode(self, js=None):
        if not js:
            js = self.js

        js = self.__mapping(js)
        js = re.sub(r'\+(?!\+)', '', js)
        js = js.replace('++', '+')

        if '[][fill][constructor]' in js:
            js = self.uneval(js)

        self.js = js
        return js

    def encode(self, js=None, wrapWithEval=False, runInParentScope=False):
        output = []
        if not js:
            js = self.js
            if not js:
                return ''

        regex = ''
        for i in self.SIMPLE:
            regex += i + '|'
        regex += '.'

        def inputReplacer(c):
            nonlocal output
            c_str = c.group()
            replacement = self.SIMPLE[c_str] if c_str in self.SIMPLE else False

            if replacement:
                output.append('[' + replacement + ']+[]')
            else:
                replacement = self.MAPPING[c_str] if c_str in self.MAPPING else False
                if replacement:
                    output.append(replacement)
                else:
                    replacement = (
                        '([]+[])[' + self.encode('constructor') + ']'
                        '[' + self.encode('fromCharCode') + ']'
                        '(' + self.encode(str(ord(c_str[0]))) + ')')
                    output.append(replacement)
                    self.MAPPING[c_str] = replacement

        re.sub(regex, inputReplacer, js)
        output = '+'.join(output)

        if re.search(r'^\d$', js):
            output += "+[]"

        if wrapWithEval:
            if runInParentScope:
                output = ('[][' + self.encode('fill') + ']'
                          '[' + self.encode('constructor') + ']'
                          '(' + self.encode('return eval') + ')()'
                          '(' + output + ')')
            else:
                output = ('[][' + self.encode('fill') + ']'
                          '[' + self.encode('constructor') + ']'
                          '(' + output + ')')

        self.js = output
        return output

    def uneval(self, js):
        js = js.replace('[][fill][constructor](', '')
        if js.endswith(')'):
            js = js[:-1]
        ev = 'return eval)()('
        if ev in js:
            js = js[(js.find(ev) + len(ev)):]
        return js

    def __mapping(self, js):
        for key, value in sorted(
                self.MAPPING.items(), key=lambda x: len(x[1]), reverse=True):
            js = js.replace(value, key)
        return js

    def __fillMissingDigits(self):
        for number in range(10):
            output = '+[]'
            if number > 0:
                output = '+!' + output
            for i in range(number - 1):
                output = '+!+[]' + output
            if number > 1:
                output = output[1:]
            self.MAPPING[str(number)] = '[' + output + ']'

    def __fillMissingChars(self):
        for key in list(self.MAPPING.keys()):
            if self.MAPPING[key] == self.USE_CHAR_CODE:
                hexidec = hex(ord(key[0]))[2:]
                digit_search = re.findall(r'\d+', hexidec)
                letter_search = re.findall(r'[^\d+]', hexidec)

                digit = digit_search[0] if digit_search else ''
                letter = letter_search[0] if letter_search else ''

                string = ('Function("return unescape")()("%%"+(%s)+"%s")'
                          % (digit, letter))
                self.MAPPING[key] = string

    def __replaceMap(self):
        def replace(pattern, replacement, src_val):
            return re.sub(pattern, replacement, src_val, flags=re.I)

        def digitReplacer(x):
            return self.MAPPING[x.group(1)]

        def numberReplacer(y):
            values = list(y.group(1))
            head = int(values[0])
            output = '+[]'
            values.pop(0)

            if head > 0:
                output = '+!' + output
            for i in range(1, head):
                output = '+!+[]' + output
            if head > 1:
                output = output[1:]

            res = '+'.join([output] + values)
            return re.sub(r'(\d)', digitReplacer, res)

        for i in range(self.MIN, self.MAX + 1):
            character = chr(i)
            value = self.MAPPING.get(character)
            original = ''

            if not value:
                continue

            while value != original:
                original = value
                for key, val in self.CONSTRUCTORS.items():
                    value = replace(r'\b' + key, val + '["constructor"]', value)
                for key, val in self.SIMPLE.items():
                    value = replace(key, val, value)

            value = replace(r'(\d\d+)', numberReplacer, value)
            value = replace(r'\((\d)\)', digitReplacer, value)
            value = replace(r'\[(\d)\]', digitReplacer, value)

            value = replace(r'GLOBAL', self.GLOBAL, value)
            value = replace(r'\+""', '+[]', value)
            value = replace(r'""', '[]+[]', value)

            self.MAPPING[character] = value

    def __replaceStrings(self):
        regex = r'[^\[\]\(\)\!\+]'
        missing = {}

        def findMissing():
            nonlocal missing
            missing = {}
            done = False
            for key, value in self.MAPPING.items():
                if re.findall(regex, value):
                    missing[key] = value
                    done = True
            return done

        def mappingReplacer(x):
            return '+'.join(list(x.group(1)))

        def valueReplacer(x):
            x_str = x.group()
            return x_str if x_str in missing else self.MAPPING[x_str]

        for key in list(self.MAPPING.keys()):
            self.MAPPING[key] = re.sub(r'\"([^\"]+)\"', mappingReplacer,
                                       self.MAPPING[key], flags=re.I)

        while findMissing():
            for key in list(missing.keys()):
                value = self.MAPPING[key]
                value = re.sub(regex, valueReplacer, value)
                self.MAPPING[key] = value
                missing[key] = value

def main():
    if len(sys.argv) < 3:
        return 1

    function = sys.argv[1].lower()
    js_file = sys.argv[-1]

    try:
        with open(js_file, 'r', encoding='utf-8') as f:
            start_js = f.read()

        jsfuck = JSUnfuckIt()

        if function == 'decode':
            decoded = jsfuck.decode(start_js)
            # حفظ النتيجة مباشرة بترميز UTF-8 لتفادي مشاكل الويندوز
            with open("output.txt", "w", encoding="utf-8") as out_f:
                out_f.write(decoded)
        elif function == 'encode':
            encoded = jsfuck.encode(start_js)
            with open("output.txt", "w", encoding="utf-8") as out_f:
                out_f.write(encoded)
    except Exception:
        pass

if __name__ == '__main__':
    sys.exit(main())