# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Johns Hopkins University
"""Tabbed dVRK monitor for multiple patient-side arms."""

from __future__ import annotations

import argparse
import os
from pathlib import Path

import crtk
from ament_index_python.packages import get_package_share_directory
from python_qt_binding import QtCore, QtWidgets
from rqt_gui_py.plugin import Plugin

from dvrk_arm_description import load_robot_config

from .arm_client import CRTKMonitorArm
from .arm_widget import CRTKArmWidget
from .ral_executor import QtRALExecutor


class ArmsPlugin(Plugin):
    """Display one dVRK arm panel per tab in a single rqt dock."""

    def __init__(self, context):
        super().__init__(context)
        arm_names = self._arm_names(context.argv())
        arm_root = Path(get_package_share_directory("dvrk_arm_description")) / "arms"

        self._ral = crtk.ral("rqt_dvrk_arms")
        self._arms = []
        self._tabs = QtWidgets.QTabWidget()
        self._tabs.setObjectName("dvrk_arms")
        self._tabs.setWindowTitle("dVRK Arms")
        for arm_name in arm_names:
            config = load_robot_config(arm_root / f"{arm_name}.yaml")
            arm = CRTKMonitorArm(self._ral, config)
            widget = CRTKArmWidget(arm)
            self._arms.append((arm, widget))
            self._tabs.addTab(widget, config.name)

        context.add_widget(self._tabs)
        self._executor = QtRALExecutor(self._ral)
        self._spin_timer = QtCore.QTimer(self._tabs)
        self._spin_timer.timeout.connect(self._executor.spin_once)
        self._spin_timer.start(10)
        self._timer = QtCore.QTimer(self._tabs)
        self._timer.timeout.connect(self._refresh)
        self._timer.start(50)

    @staticmethod
    def _arm_names(arguments):
        parser = argparse.ArgumentParser(add_help=False)
        parser.add_argument("--arm", action="append", dest="arms")
        options, unknown = parser.parse_known_args(arguments)
        if unknown:
            raise ValueError("unknown plugin arguments: {}".format(" ".join(unknown)))
        names = options.arms or [
            name for name in os.environ.get("DVRK_RQT_ARMS", "").split(",") if name
        ]
        if not names:
            raise ValueError("provide at least one --arm")
        return tuple(dict.fromkeys(names))

    def _refresh(self):
        for arm, widget in self._arms:
            widget.update_snapshot(arm.snapshot())

    def shutdown_plugin(self):
        self._timer.stop()
        self._spin_timer.stop()
        self._executor.shutdown()
