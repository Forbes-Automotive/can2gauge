import math
import os
import sys

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from can2gauge_logger.protocol import Channel  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


def test_graph_views_take_live_and_whole_data(app):
    from can2gauge_logger.ui.graph import MODES, GraphView

    graph = GraphView(live=True)
    channels = [Channel(f"k{i}", f"Value {i}", "u") for i in range(12)]  # past the 8 hues: dashed lines
    graph.set_channels(channels)
    for start in range(0, 3000, 100):  # appends while the plot holds views of the data
        times = [t / 10 for t in range(start, start + 100)]
        graph.append(times, [[math.sin(t) if t % 7 else math.nan for t in times] for _ in channels])
        for mode in range(len(MODES)):
            graph.mode_box.setCurrentIndex(mode)
            graph._redraw()
    assert graph.sample_count() == 3000
    graph.set_all_visible(False)
    graph.set_all_visible(True)
    review = GraphView(live=False)
    review.set_channels(channels[:2])
    review.set_data([0.0, 0.1, 0.2], [[1.0, 2.0, 3.0], [math.nan, 1.0, 1.0]])
    review._redraw()


def test_main_window_opens_and_saves_settings(app, tmp_path):
    from can2gauge_logger.ui.main_window import MainWindow

    window = MainWindow(str(tmp_path / "config.json"))
    window._save_settings()
    assert os.path.exists(tmp_path / "config.json")
    window.close()
