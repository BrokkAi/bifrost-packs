"""Uses that only another module shows."""

import exports
import private_names
from exports import imported_elsewhere
from private_names import _imported, _renamed as renamed

print(exports.read_by_attribute, imported_elsewhere)
print(private_names._read_by_attribute, _imported, renamed)
