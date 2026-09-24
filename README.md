# rqt_dvrk

dVRK ROS 2 rqt plugins, using PyQt5 through `python_qt_binding`.  It uses
`dvrk_python` for Console and System controls and `dvrk_arm_description` for
arm configuration.

See the [dVRK documentation](https://dvrk.readthedocs.io/) for installation and
system configuration guidance.

```bash
rqt --standalone rqt_dvrk/Console
rqt --standalone rqt_dvrk/System
rqt --standalone rqt_dvrk/Arm --args --arm PSM1
rqt --standalone rqt_dvrk/Arms --args --arm PSM1 --arm ECM
rqt --standalone rqt_dvrk/Diagnostics
```

Use `--console NAME` or `--system NAME` when the dVRK namespaces differ from
the defaults.

For a Classic model cart, first start:

```bash
ros2 launch dvrk_model patient_cart.launch.py generation:=Classic
```

Then start the System and Console panels in separate terminals. `Home system`
and `Power off` deliberately require confirmation. Use the Console panel to
start/stop teleoperation, set scale, and select a teleoperation component.
