# rs_battery_condition
### Author: Nathan McIntosh

---
## About
Monitor your Mac's battery cycle count, condition, and maximum capacity. Put the results in a SQLite database. This tool is meant to be run as a cronjob to track your battery's stats over time. NB: as far as I can tell, maximum capacity is only listed in macOS 11+ (Big Sur). If using an earlier version of macOS, you'll have to manually remove the code that searches for maximum capacity and saves it in the database. 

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
1. Optional: add a cronjob to run it as often as you like. To edit your cronjobs: `crontab -e`. Then add a line like this: `30 6 * * * /path/to/this/repo/rs_battery_condition/target/release/rs_battery_condition /path/to/your/battery_condition.db >> /tmp/get_battery_condition.log 2>&1`
    - `30 6 * * *` means run the tool every day at 06:30. See a site like [this](https://crontab.guru) to help figure out how often you want to run the tool. 
    - The ` >> /tmp/get_battery_condition.log 2>&1` will pipe any errors to the log `/tmp/get_battery_condition.log`. Useful for debugging issues while setting up the cronjob. 
    - Be *sure* that all paths are absolute paths. Cron does not run in the same interactive environment with the same paths as you do, and so needs to be pointed directly to everything. 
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
