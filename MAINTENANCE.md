# GeTransit Georgian alert translations

This directory is the root of the standalone public translation repository.
Only public MTA text, Georgian translations, fingerprints of previously checked
messages, and monitoring files belong here. Never copy the app or its keys here.

The scheduled workflow checks four public MTA feeds every six hours. A failed
review with a list in the run summary means the feed has new wording. A feed
failure also fails the job. A changed station or time may already be handled
by the app's on-device rules. The monitor cannot judge translation quality.

1. Check each new message against the current app. If already covered, add
   the fingerprint from the report to reviewed.txt, one per line.
2. Otherwise add the exact English text and reviewed Georgian translation
   to the indicated section of ka.json. Preserve route tokens and numbers.
   Use escaped newlines for multi-line messages.
3. Increase version for every dictionary change, including corrections or
   rollbacks. Run python3 monitor.py --validate before merging to main.
4. Run python3 monitor.py to check the latest feeds. A clean report means
   no unseen messages were found in that snapshot.

The app fetches ka.json from main. It accepts only newer valid versions.
No workflow edits the dictionary automatically. Keep GitHub Actions enabled
and check the Actions tab for missed or disabled schedules.
