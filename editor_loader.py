import Ui_editor
import sys
import json
import markdown
from PyQt5 import QtWidgets, QtGui
from PyQt5 import *
from PyQt5.QtWidgets import *
sys.path.append("./core")
import code_highlight
import zhmd_compiler



class Editor:

    app = None
    window = None
    ui = None
    highlight_setting = None
    isopen = False
    FilePath = None

    CodeFont = None
    PreviewFont = None
    StatusFont = None

    font_setting_path = ''
    # CodeHighlightSetting = {
    #     "style": CodeFont + " " + CodeSize,
    #     "regex": "((标题1：|标题一：)(.*)$)|((标题2：|标题二：)(.*)$)|((标题3：|标题三：)(.*)$)"+ \
    #         "|((标题4：|标题四：)(.*)$)|((标题5：|标题五：)(.*)$)" + \
    #         "|(——分割线———\\s*$)|((要点：)(.*)$)|((区块)：(.*)$)" + \
    #         "|((插入代码)\\s*（(.*)）：\\s*$)|((插入完毕。)\\s*$)" + \
    #         "|((插入链接，)\\s*名为【(.*)】，\\s*地址为（(.*)）\\s*$)" + \
    #         "|((插入图片：)(.*)\\s*$)|((导入代码)\\s*（(.*)），\\s*地址为（(.*)）\\s*$)",
    #     "groups": {
    #         "1": "color=\"#3887b3\"",   # 标题
    #         "4": "color=\"#3887b3\"",
    #         "7": "color=\"#3887b3\"",
    #         "10": "color=\"#3887b3\"",
    #         "13": "color=\"#3887b3\"",
    #         "16": "color=\"#3887b3\"",  # 分割线
    #         "18": "color=\"#3887b3\"",  # 要点
    #         "21": "color=\"#548346\"",  # 区块
    #         "24": "color=\"#3887b3\"",  # 插入代码
    #         "25": "color=\"#47975d\"",  # 代码类型
    #         "27": "color=\"#3887b3\"",  # 插入完毕
    #         "29": "color=\"#3887b3\"",  # 插入链接
    #         "30": "color=\"#217db9\"",  # 链接名
    #         "31": "color=\"#598896\"; textdecoration: underline",   # 地址名
    #         "33": "color=\"#3887b3\"",  # 导入代码
    #         "34": "color=\"#47975d\"",  # 代码类型
    #         "36": "color=\"#598896\"; textdecoration: underline"   # 代码地址
    #     }
    # }

    def __init__(self, highlight_setting_path, font_setting_path):
        self.highlight_setting = json.load(
            open(highlight_setting_path, 'r', encoding="utf-8"))
        self.font_setting_path = font_setting_path
        self._UiInit()
        self._ActionInit()
        self._FontInit(
            json.load(open(font_setting_path, 'r', encoding="utf-8")))
        self.window.show()
        sys.exit(self.app.exec_())

    def _SetFont(self, font):
        json.dump(font, open(self.font_setting_path, 'w'))      # 写入配置
        self.CodeFont = font['CodeFont']
        self.PreviewFont = font['PreviewFont']
        self.StatusFont = font['StatusFont']
        self.ui.CodePlainTextEdit.setFont(QtGui.QFont(self.CodeFont['family'], self.CodeFont['size'], 50))
        self.ui.StatusTextEdit.setFont(QtGui.QFont(self.StatusFont['family'], self.StatusFont['size'], 50))
        self.UpdateCode()

    def _FontInit(self, font):
        self.CodeFont = font['CodeFont']
        self.PreviewFont = font['PreviewFont']
        self.StatusFont = font['StatusFont']
        self._SetFont(font)

    def _UiInit(self):
        self.app = QtWidgets.QApplication(sys.argv)
        self.window = QtWidgets.QMainWindow()
        self.ui = Ui_editor.Ui_Editor()
        self.ui.setupUi(self.window)
        # 这里设置一下取消自动换行
        # 这里的参数为零代表不自动换行
        self.ui.CodePlainTextEdit.setWordWrapMode(0)
        self.ui.StatusTextEdit.setWordWrapMode(0)
        self.ui.StatusTextEdit.setReadOnly(True)  # 这里顺便设置一下只读属性

    def _ActionInit(self):
        self.ui.CodePlainTextEdit.textChanged.connect(self.UpdateCode)
        self.ui.actionOpen.triggered.connect(self.Open)
        self.ui.actionSave.triggered.connect(self.Save)
        self.ui.action_as_Markdown.triggered.connect(self.ExportAsMarkdown)
        self.ui.action_as_HTML.triggered.connect(self.ExportAsHTML)
        self.ui.actionCodeFont.triggered.connect(self.SetCodeFont)
        self.ui.actionPreviewFont.triggered.connect(self.SetPreviewFont)
        self.ui.actionStatusFont.triggered.connect(self.SetStatusFont)
        self.ui.actionOpen.setShortcut('Ctrl+O')
        self.ui.actionSave.setShortcut('Ctrl+S')

    def Open(self):
        tmp = self.FilePath
        self.FilePath, _ = QFileDialog.getOpenFileName(
            self.window, '选择一个文件', '', '所有文件(*)')
        if self.FilePath == '' and (self.isopen is True):
            self.FilePath = tmp
            return None
        elif self.FilePath == '' and (self.isopen is False):
            return None
        self.isopen = True
        file = open(self.FilePath, 'r', encoding='utf-8')
        self.ui.CodePlainTextEdit.setPlainText(file.read())
        file.close()
        self.UpdateStatus("打开成功")

    def Save(self):
        if self.isopen is False:
            self.Open()
            if self.isopen is False:
                # 如果用户还是没有打开
                QMessageBox.warning(self.window, '警告', '警告：未打开文件，请选择文件后保存')
                return None
            self.isopen = True
        file = open(self.FilePath, 'w', encoding='utf-8')
        file.write(self.ui.CodePlainTextEdit.toPlainText())
        file.close()
        self.UpdateStatus('保存成功')

    def ExportAsMarkdown(self):
        zhmd_code = self.ui.CodePlainTextEdit.toPlainText()
        compiler = zhmd_compiler.ZHMDCompiler(
            zhmd_code, self.highlight_setting)
        md_code = compiler.toMarkdown()

        FilePath, _ = QFileDialog.getOpenFileName(
            self.window, '选择一个文件', '', '所有文件(*)')
        if FilePath == '':
            QMessageBox.warning(self.window, '警告', '警告：未打开文件，请选择文件后导出')
            return None
        file = open(FilePath, 'w', encoding='utf-8')
        file.write(md_code)
        file.close()
        self.UpdateStatus('已导出为Markdown')

    def ExportAsHTML(self):
        zhmd_code = self.ui.CodePlainTextEdit.toPlainText()
        compiler = zhmd_compiler.ZHMDCompiler(
            zhmd_code, self.highlight_setting)
        md_code = compiler.toMarkdown()
        html_code = markdown.markdown(md_code)

        FilePath, _ = QFileDialog.getOpenFileName(
            self.window, '选择一个文件', '', '所有文件(*)')
        if FilePath == '':
            QMessageBox.warning(self.window, '警告', '警告：未打开文件，请选择文件后导出')
            return None
        file = open(FilePath, 'w', encoding='utf-8')
        file.write(html_code)
        file.close()
        self.UpdateStatus('已导出为HTML')

    def SetCodeFont(self):
        font = self.getFont()
        if font == None:
            # 用户直接关闭字体设置框
            return None
        self._SetFont({
            "CodeFont": {
                "family": font.family(),
                "size": font.pixelSize()
            },
            "PreviewFont": self.PreviewFont,
            "StatusFont": self.StatusFont
        })
        self.UpdateStatus("代码字体设置成功")

    def SetPreviewFont(self):
        font = self.getFont()
        if font == None:
            # 用户直接关闭字体设置框
            return None
        self._SetFont({
            "CodeFont": self.CodeFont,
            "PreviewFont": {
                "family": font.family(),
                "size": font.pointSize()
            },
            "StatusFont": self.StatusFont
        })
        self.UpdateStatus("预览字体设置成功")

    def SetStatusFont(self):
        font = self.getFont()
        if font == None:
            # 用户直接关闭字体设置框
            return None
        self._SetFont({
            "CodeFont": self.CodeFont,
            "PreviewFont": self.PreviewFont,
            "StatusFont": {
                "family": font.family(),
                "size": font.pointSize()
            }
        })
        self.UpdateStatus("状态栏字体设置成功")

    def getFont(self):
        font, ischange = QFontDialog.getFont()
        if ischange == True:
            # 检测到字体被设置，防止用户关闭字体设置窗口但是我们不知道
            return font
        else:
            return None

    def UpdateCode(self):
        zhmd_code = self.ui.CodePlainTextEdit.toPlainText()
        compiler = zhmd_compiler.ZHMDCompiler(
            zhmd_code, self.highlight_setting)
        self.ui.ShowTextBrowser.setMarkdown(
            "<font face=\"" + self.PreviewFont['family'] + "\" size=" + str(self.PreviewFont['size']) + ">" + compiler.toMarkdown() + "</font>")

    def UpdateStatus(self, status):
        self.ui.StatusTextEdit.append(status + '\n')

        # tmp = zhmd_code
        # self.ui.CodePlainTextEdit.appendHtml(self.RenderCode(tmp))

    # def RenderCode(self, s) -> str:
    #     hl = code_highlight.ZHMDCodeHighLight(self.CodeHighlightSetting['groups'],
    #         self.CodeHighlightSetting['regex'], s)
    #     return hl.getHighLightHTML()
