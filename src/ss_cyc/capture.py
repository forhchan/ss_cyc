import os
from time import strftime

import keyboard
import numpy as np
import win32con
import win32gui
import win32ui


SCREENSHOT_SAVE_PATH = r"C:\screenshot"


class WindowCapture:
    def __init__(self) -> None:
        self._init_offset_variables()

    def _init_offset_variables(self):
        """offset 관련 변수 초기화"""
        self.temp_offset_x = 0
        self.temp_offset_y = 0
        self.temp_offset_center_x = 0
        self.temp_offset_center_y = 0

    def _update_offset_variables(
        self, screen_w: int, screen_h: int, start_x: int = 0, start_y: int = 0
    ):
        """offset 변수 업데이트"""
        self.temp_offset_x += start_x
        self.temp_offset_y += start_y
        self.temp_offset_center_x = self.temp_offset_x + screen_w // 2
        self.temp_offset_center_y = self.temp_offset_y + screen_h // 2

    def _screenshot(
        self, xywh: list = None, save: bool = False, full_screen_capture: bool = False
    ):
        """
        setting screenshot [x, y, w, h]
        When saving the screenshot
        nymber : 'imgs/' + str(number) + '.jpg'
        Save : True
        fullscreenshot : if not set anything
        """
        try:
            if full_screen_capture:
                hwnd = win32gui.GetDesktopWindow()
                win_rect = win32gui.GetWindowRect(hwnd)
                w = win_rect[2] - win_rect[0]
                h = win_rect[3] - win_rect[1]
                start_x, start_y, screen_w, screen_h = (0, 0, w, h)
                border_pixels = 0
                titlebar_pixels = 0
                self._init_offset_variables()
                self._update_offset_variables(screen_w, screen_h)
            else:
                hwnd = self.hwnd
                w, h = self.w, self.h
                border_pixels = self.border_pixels
                titlebar_pixels = self.titlebar_pixels

                if xywh:
                    start_x, start_y, screen_w, screen_h = xywh
                    self._update_offset_variables(screen_w, screen_h, start_x, start_y)
                else:
                    start_x, start_y = 0, 0
                    screen_w, screen_h = w, h
                    self._update_offset_variables(screen_w, screen_h)

            wDC = win32gui.GetWindowDC(hwnd)
            dcObj = win32ui.CreateDCFromHandle(wDC)
            cDC = dcObj.CreateCompatibleDC()
            dataBitMap = win32ui.CreateBitmap()
            dataBitMap.CreateCompatibleBitmap(dcObj, screen_w, screen_h)
            cDC.SelectObject(dataBitMap)
            cDC.BitBlt(
                (-start_x, -start_y),
                (w, h),
                dcObj,
                (border_pixels, titlebar_pixels),
                win32con.SRCCOPY,
            )

            if save or keyboard.is_pressed("t"):
                self._save_screenshot(cDC, dataBitMap)

            signedIntsArray = dataBitMap.GetBitmapBits(True)
            img = np.frombuffer(signedIntsArray, dtype="uint8")
            img.shape = (screen_h, screen_w, 4)

            self._cleanup_resources(hwnd, dcObj, cDC, wDC, dataBitMap)

            img = img[..., :3]
            img = np.ascontiguousarray(img)

            return img

        except Exception as e:
            print(f"Error during screenshot: {str(e)}")
            return None

    def _save_screenshot(self, cDC, dataBitMap):
        """스크린샷 저장"""
        curr_time = strftime("_%Y%m%d_%H%M%S")
        if not os.path.isdir(SCREENSHOT_SAVE_PATH):
            os.makedirs(SCREENSHOT_SAVE_PATH)
        dataBitMap.SaveBitmapFile(
            cDC, os.path.join(SCREENSHOT_SAVE_PATH, curr_time + ".jpg")
        )

    def _cleanup_resources(self, hwnd, dcObj, cDC, wDC, dataBitMap):
        """리소스 해제"""
        dcObj.DeleteDC()
        cDC.DeleteDC()
        win32gui.ReleaseDC(hwnd, wDC)
        win32gui.DeleteObject(dataBitMap.GetHandle())

    def get_screen_position(self, pos):
        return (pos[0] + self.temp_offset_x, pos[1] + self.temp_offset_y)

    def _calculate_click_position(
        self, x: int, y: int, dx: int, dy: int, offset: int
    ) -> tuple:
        """클릭 위치를 계산하는 헬퍼 함수"""
        return (int(self.temp_offset_x + x + dx + offset), int(self.temp_offset_y + y + dy))
