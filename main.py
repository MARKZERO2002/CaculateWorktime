import os
import pandas as pd
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView

from caculate_worktime import caculate_worktime, format_minutes

class OvertimeApp(App):
    def build(self):
        self.total_overtime_minutes = 0

        # 设置界面布局
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)

        # 文件路径输入框
        self.file_input = TextInput(hint_text="请输入文件路径", size_hint=(1, None), height=40)
        layout.add_widget(self.file_input)

        # 显示结果的 Label
        self.result_label = Label(text="请上传文件进行加班计算", size_hint_y=None, height=40)
        layout.add_widget(self.result_label)

        # 计算按钮
        calc_button = Button(text="计算加班时长", size_hint=(1, None), height=50)
        calc_button.bind(on_press=self.on_calculate)
        layout.add_widget(calc_button)

        # 滚动区域来显示日志
        self.scroll_view = ScrollView(size_hint=(1, None), height=300)
        self.log_label = Label(
            text="",
            size_hint_y=None,
            height=0,
            text_size=(self.scroll_view.width, None),
            halign="left",
            valign="top",
        )
        self.scroll_view.bind(width=self._update_log_width)
        self.scroll_view.add_widget(self.log_label)
        layout.add_widget(self.scroll_view)

        return layout

    def _update_log_width(self, instance, width):
        self.log_label.text_size = (width, None)

    def append_log(self, message):
        if self.log_label.text:
            self.log_label.text += "\n"
        self.log_label.text += str(message)
        self.log_label.texture_update()
        self.log_label.height = max(self.log_label.texture_size[1] + 10, self.scroll_view.height)
        self.scroll_view.scroll_y = 0

    def on_calculate(self, _instance):
        self.log_label.text = ""
        file_path = self.file_input.text.strip()
        month_diff = caculate_worktime(file_path, self.append_log)
        if month_diff is None:
            self.result_label.text = "计算失败，请检查文件路径"
            return

        self.total_overtime_minutes += month_diff
        self.append_log("")
        self.append_log(
            f"总计加班时长(本次会话): {format_minutes(self.total_overtime_minutes)} "
            "(注:由于精确到分钟计算，所以可能存在误差)"
        )
        self.result_label.text = (
            f"加班时长: {format_minutes(month_diff)} | "
            f"总计: {format_minutes(self.total_overtime_minutes)}"
        )


if __name__ == '__main__':
    OvertimeApp().run()