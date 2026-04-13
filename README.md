Looks up BPMs for songs in a YouTube Music CSV export using the Tunebat API,
then outputs a new CSV sorted by BPM.

Before using, generate your CSV by going to https://www.tunemymusic.com/transfer and select 'Export to File' as destination

Usage:
```cmd
python -m venv venv
.\venv\Scripts\activate.bat
pip install requests python-dotenv (first run only)
python sorter.py <path\to\csvfile>
```