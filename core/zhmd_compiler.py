import re
from pathlib import Path
import markdown

import code_highlight


class ZHMDCompiler:
    TITLE_1 = "(标题1：|标题一：)(.*)$"
    TITLE_2 = "(标题2：|标题二：)(.*)$"
    TITLE_3 = "(标题3：|标题三：)(.*)$"
    TITLE_4 = "(标题4：|标题四：)(.*)$"
    TITLE_5 = "(标题5：|标题五：)(.*)$"
    DIV_LINE = "——分割线——\\s*$"
    LIST = "要点：(.*)$"
    BLOCK = "区块：(.*)$"
    CODE_START = "插入代码\\s*（(.*)）：\\s*$"
    CODE_END = "插入完毕。\\s*$"
    LINK = "插入链接，\\s*名为【(.*)】，\\s*地址为（(.*)）\\s*$"
    IMAGE = "插入图片：(.*)\\s*$"
    IMPORT_CODE = "导入代码\\s*（(.*)），\\s*地址为（(.*)）\\s*$"
    # 有时间的话就再加一个导入.zhmd，但是由于要防止循环引用，这个涉及到图算法，有点麻烦，一天时间不太够，就先搁着把

    codelines = []                       # 代码
    highlight_setting = {}               # 高亮配置

    NoneTypeCodeHighLightSetting = {    # 无类型代码，全部黑色
        "style": "face=\"Consolas\" size=2",
        "regex": "(.|\\n)*",            # 匹配任意包括换行符的字符
        "groups": {
            "0": "color=\"Black\""
        }
    }

    def __init__(self, code: str, highlight_setting: dict):
        # 将代码传进来
        self.codelines = code.splitlines()
        self.highlight_setting = highlight_setting

    def isCodeEnd(self) -> bool:
        if len(self.codelines) == 0:
            return True
        return False

    def getCodeLine(self) -> str:
        result = self.codelines[0]
        self.codelines.pop(0)
        return result

    def toMarkdown(self) -> str:
        result = ''         # 返回的
        while self.isCodeEnd() is False:
            # 遍历每一行
            line = self.getCodeLine()
            if len(line)>=1:
                while line[-1] == '、' and self.isCodeEnd() == True:
                    # 只要还有续行符
                    line = line[0:-1] + self.getCodeLine()
            space = re.match("\\s*", line)          # 保留前面的空格
            result += space.group(0)
            line = line[space.span()[1]:]
            result += self.ParseStatement(line)
            result += "\n"
        return markdown.markdown(result)

    def ParseStatement(self, statement: str) -> str:
        if len(statement) >= 1 and statement[0] == '\\':
            # 只是一个普通的段落
            return statement[1:]

        matchObj = re.match(self.TITLE_1, statement)
        if matchObj != None:
            return "# " + matchObj.group(2) + "<br/>"

        matchObj = re.match(self.TITLE_2, statement)
        if matchObj != None:
            return "## " + matchObj.group(2) + "<br/>"

        matchObj = re.match(self.TITLE_3, statement)
        if matchObj != None:
            return "### " + matchObj.group(2) + "<br/>"

        matchObj = re.match(self.TITLE_4, statement)
        if matchObj != None:
            return "#### " + matchObj.group(2) + "<br/>"

        matchObj = re.match(self.TITLE_5, statement)
        if matchObj != None:
            return "##### " + matchObj.group(2) + "<br/>"

        matchObj = re.match(self.DIV_LINE, statement)
        if matchObj != None:
            return "- - -"

        matchObj = re.match(self.LIST, statement)
        if matchObj != None:
            return "* " + matchObj.group(1)

        matchObj = re.match(self.BLOCK, statement)
        if matchObj != None:
            return "> " + matchObj.group(1)

        matchObj = re.match(self.CODE_START, statement)
        if matchObj != None:
            if self.isCodeEnd() is True:
                return ''           # 没有写插入完毕

            code_type = matchObj.group(1)       # 代码类型
            highlight_info = None               # 高亮信息

            if (code_type not in self.highlight_setting) is True:
                # 没有进行配置的代码，默认按照NoneTypeCodeHighLightSetting
                highlight_info = self.NoneTypeCodeHighLightSetting
            else:
                highlight_info = self.highlight_setting[code_type]
            # 获取需要渲染的代码
            code = ''
            tmp = self.getCodeLine()
            flag = True
            while (re.match(self.CODE_END, tmp) == None) and (flag is True):
                code += tmp + '\n'
                if self.isCodeEnd() is False:
                    tmp = self.getCodeLine()
                else:
                    flag = False
                
            # 开始进行高亮渲染
            hl = code_highlight.ZHMDCodeHighLight(
                highlight_info["groups"], highlight_info["regex"], code)
            return "" + \
                "<div style=\"background: #F8F8F8; " + \
                "border: 1px #CCCCCC solid; padding-left: 10px; " + \
                "padding-top: 10px; border-radius: 5px;\">" + \
                "<font " + highlight_info["style"] + ">" + \
                hl.getHighLightHTML() + "</font></div>"

        matchObj = re.match(self.LINK, statement)
        if matchObj != None:
            return '[' + matchObj.group(1) + '](' + matchObj.group(2) + ')'

        matchObj = re.match(self.IMAGE, statement)
        if matchObj != None:
            return "![" + matchObj.group(1) + "](" + matchObj.group(2) + ')'

        matchObj = re.match(self.IMPORT_CODE, statement)
        if matchObj != None:
            codetype = matchObj.group(1)
            codepath = Path(matchObj.group(2))
            if (codepath.exists() and codepath.is_file()) is False:
                # 没有文件或这是文件夹
                return ''
            codefile = open(codepath.absolute(), 'r', encoding='utf-8')
            code = codefile.read()
            highlight_info = None

            if (code_type not in self.highlight_setting) is True:
                # 没有进行配置的代码，默认按照NoneTypeCodeHighLightSetting
                highlight_info = self.NoneTypeCodeHighLightSetting
            else:
                highlight_info = self.highlight_setting[code_type]

            highlight_info = self.highlight_setting[codetype]
            hl = code_highlight.ZHMDCodeHighLight(
                highlight_info["groups"], highlight_info["regex"], code)
            return '\n' + hl.getHighLightHTML() + '\n'
        return statement

