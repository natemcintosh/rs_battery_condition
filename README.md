# rs_battery_condition
### Author: Nathan McIntosh

---
## About
Monitor your Mac's battery cycle count, condition, and maximum capacity. Put the results in a SQLite database. This tool is meant to be run on a schedule (e.g. with launchd) to track your battery's stats over time. NB: as far as I can tell, maximum capacity is only listed in macOS 11+ (Big Sur). If using an earlier version of macOS, you'll have to manually remove the code that searches for maximum capacity and saves it in the database. 

Couldn't this just be a pretty basic shell script? Definitely. But I want to get more familiar with Rust. 

---
## Setup
1. Make sure you have the [Rust programming language installed](https://www.rust-lang.org)
1. Clone this repo to a location on your computer: `git clone https://github.com/natemcintosh/rs_battery_condition.git`
1. Create the database somewhere on your system, e.g. `sqlite3 /path/to/your/battery_condition.db < create_battery_condition_table.sql`
1. Build in release mode: `cargo build --release`
1. Optional: test whether it works with your database: 
    1. Run the tool: `./target/release/rs_battery_condition /path/to/your/battery_condition.db`
    1. Check that a row was added to the database: `sqlite3 /path/to/your/battery_condition.db < print_table.sql`
1. Optional: schedule it with launchd so it runs regularly. Unlike cron, launchd runs a job that came due while the Mac was asleep once it wakes, instead of skipping it. Save something like this as `~/Library/LaunchAgents/com.user.battery-condition.plist`:
    ```xml
    <?xml version="1.0" encoding="UTF-8"?>
    <!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
    <plist version="1.0">
    <dict>
        <key>Label</key>
        <string>com.user.battery-condition</string>
        <key>ProgramArguments</key>
        <array>
            <string>/path/to/this/repo/rs_battery_condition/target/release/rs_battery_condition</string>
            <string>/path/to/your/battery_condition.db</string>
        </array>
        <key>StartCalendarInterval</key>
        <dict>
            <key>Hour</key>
            <integer>18</integer>
            <key>Minute</key>
            <integer>30</integer>
        </dict>
        <key>StandardOutPath</key>
        <string>/Users/you/Library/Logs/battery_condition.log</string>
        <key>StandardErrorPath</key>
        <string>/Users/you/Library/Logs/battery_condition.log</string>
    </dict>
    </plist>
    ```
    - This runs the tool every day at 18:30. Change `Hour` and `Minute` to suit.
    - Load it with `launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.user.battery-condition.plist`, and trigger a test run with `launchctl kickstart gui/$(id -u)/com.user.battery-condition`.
    - Any errors go to the log file named in `StandardErrorPath`.
    - Be *sure* that all paths are absolute paths. launchd does not run in the same interactive environment with the same paths as you do, and so needs to be pointed directly to everything. 
---
## Plotting
`plot_battery_condition.py` draws maximum capacity and cycle count over time from the database. It is a [uv](https://docs.astral.sh/uv/) script, so it declares its own dependencies and needs no virtualenv setup:

```
./plot_battery_condition.py                         # opens a window, uses ./battery_condition.db
./plot_battery_condition.py -o battery.png          # save to a file instead
./plot_battery_condition.py /path/to/your.db -o battery.png
```

Here's what nearly six years of readings from my own laptop look like:

![Maximum capacity and cycle count plotted over time, from January 2021 to August 2026. Capacity steps down from 100% to 84% while the cycle count climbs to 405.](battery_condition.png)
