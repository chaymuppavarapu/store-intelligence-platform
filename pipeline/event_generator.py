import subprocess
import sys

python_exe = sys.executable

print("Using Python:", python_exe)

print("\n================================")
print("RUNNING ENTRY PIPELINE")
print("================================")

subprocess.run(
    [python_exe, "pipeline/entry_exit_events.py"],
    check=True
)

print("\n================================")
print("RUNNING ZONE PIPELINE")
print("================================")

subprocess.run(
    [python_exe, "pipeline/zone_events.py"],
    check=True
)

print("\n================================")
print("RUNNING BILLING PIPELINE")
print("================================")

subprocess.run(
    [python_exe, "pipeline/billing_events.py"],
    check=True
)

print("\n================================")
print("ALL PIPELINES COMPLETE")
print("================================")