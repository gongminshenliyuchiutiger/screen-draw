# Styles for Screen Draw Program

TOOLBAR_STYLE = """
QWidget#Toolbar {
    background-color: rgba(25, 25, 25, 180);
    border: 1px solid rgba(255, 255, 255, 45);
    border-radius: 16px;
}

QPushButton {
    background-color: transparent;
    color: #f0f0f0;
    border: none;
    border-radius: 10px;
    padding: 6px;
    min-width: 32px;
    min-height: 32px;
}

QPushButton:hover {
    background-color: rgba(255, 255, 255, 35);
}

QPushButton:checked {
    background-color: rgba(0, 120, 212, 180);
    border: 1px solid rgba(255, 255, 255, 90);
    color: white;
}

QLabel {
    color: #e0e0e0;
    font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
    font-size: 13px;
}

#CopyrightLabel {
    color: rgba(255, 255, 255, 120);
    font-size: 10px;
    margin-top: 6px;
}

QColorDialog QLabel {
    color: #333333;
}

QSlider::groove:horizontal {
    border: none;
    height: 4px;
    background: rgba(255, 255, 255, 30);
    border-radius: 2px;
}

QSlider::handle:horizontal {
    background: #ffffff;
    border: 1px solid #555555;
    width: 14px;
    height: 14px;
    margin: -5px 0;
    border-radius: 7px;
}

#FoldButton, #HideButton, #ThicknessAdjButton {
    background-color: rgba(255, 255, 255, 15);
    border-radius: 6px;
}

#ThicknessAdjButton {
    min-width: 24px;
    min-height: 24px;
    max-width: 24px;
    max-height: 24px;
    padding: 2px;
    font-weight: bold;
}

#ThicknessPreview {
    background-color: white;
}

QLineEdit#OverlayInput {
    background-color: rgba(255, 255, 255, 0.8);
    border: 1px solid #0078d4;
    border-radius: 4px;
    padding: 2px;
}
"""
