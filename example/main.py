import json
import sys
sys.path.append('D:\\MyProject\\zhmd\\core')
import zhmd_compiler
import code_highlight

if __name__ == '__main__':
    hl_info = json.load(open('./setting.json', 'r', encoding="utf-8"))
    cpl = zhmd_compiler.ZHMDCompiler(open("./script.zhmd", 'r', encoding="utf-8").read(), hl_info)
    out_file = open("./result.md", 'w', encoding="utf-8")
    out_file.write(cpl.toMarkdown())