Put your Hunter key into '.env' (project root):

env
HUNTER_API_KEY=your_key_here


Architecture (short):
- 'HunterClient' calls Hunter.io API.
- 'InMemoryStorage' stores results (CRUD) in a dict.
- 'HunterLookupService' orchestrates: calls client and saves returned 'data' into storage.

Commands:

bash
python -m pip install -r requirements.txt
python -m pytest
python -m mypy src



Live Hunter API calls (PowerShell, real requests):

powershell

$env:PYTHONWARNINGS="ignore::UserWarning"
python -m flake8 src tests
Remove-Item Env:\PYTHONWARNINGS

$env:PYTHONPATH='src'
python -c "from hunter_sdk.client import HunterClient; from hunter_sdk.config import HunterConfig; c=HunterClient(HunterConfig.from_env()); print(c.get_account()); c.close()"

$env:PYTHONPATH='src'
python -c "from hunter_sdk.client import HunterClient; from hunter_sdk.config import HunterConfig; c=HunterClient(HunterConfig.from_env()); print(c.verify_email(email='test@example.com')); c.close()"

$env:PYTHONPATH='src'
python -c "from hunter_sdk.client import HunterClient; from hunter_sdk.config import HunterConfig; c=HunterClient(HunterConfig.from_env()); print(c.search_domain(domain='youtube.com', limit=5)); c.close()"
