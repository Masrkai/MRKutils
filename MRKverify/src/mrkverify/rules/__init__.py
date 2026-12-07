from .required_fields import rule_required_fields
from .types_dates import rule_date_format, rule_field_types
from .disjointness import rule_category_disjointness, rule_last_modified_known
from .unknown_keys import rule_unknown_keys

BASE_RULES = [
    rule_required_fields,
    rule_field_types,
    rule_date_format,
    rule_category_disjointness,
    rule_last_modified_known,
    rule_unknown_keys,
]
