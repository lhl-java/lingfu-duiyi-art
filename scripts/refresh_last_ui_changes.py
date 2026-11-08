"""Refresh only the changed purchase and choice states; preserve other batches."""
from ui_batch_tools import export_batch
from compose_play_entry_ui import product,purchase
from compose_battle_ui_designs import choices
export_batch('play-entry',[('ui-030',product),('ui-031',purchase)])
export_batch('battle-design',[('ui-023',choices)])
