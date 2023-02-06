import html
import re
from unittest import result


class ZHMDCodeHighLight:
    render_info = []
    text = ''
    regex = ''

    def __init__(self, render_info, regex, text):
        self.render_info = render_info
        self.text = text
        self.regex = regex

    def StrToHTMLText(self, text) -> str:
        result = str(text)
        result = result.replace("&", "&amp;")
        result = result.replace(" ", "&nbsp;")
        result = result.replace("<", "&lt;")
        result = result.replace(">", "&gt;")
        result = result.replace("\"", "&quot;")
        result = result.replace("\'", "&apos;")
        result = result.replace("\t", "&#9;")
        result = result.replace("\n", "<br>")
        return result

    def getHighLightHTML(self) -> str:
        # 做词法分析
        render_text = ''            # 渲染文本
        while self.text != '':
            matcher = re.match(self.regex, self.text)
            if matcher == None:
                # 匹配失败，直接返回之前成功匹配的文本
                return render_text
            position = matcher.span()
            self.text = self.text[position[1]:]
            render_text += self.addRenderText(matcher)
        return render_text

    def addRenderText(self, matcher):
        groups_list = list(self.render_info)
        for i in groups_list:
            tmp_group = matcher.group(int(i))
            if tmp_group != None:
                # 匹配到了group
                return "<font " + self.render_info[i] + \
                    ">" + self.StrToHTMLText(tmp_group) + "</font>"
        return "<font>"+self.StrToHTMLText(tmp_group)+"</font>"           # 什么都没有匹配到
