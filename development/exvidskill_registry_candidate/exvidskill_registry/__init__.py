"""Development candidate for a project-local EXVIDSkill character registry."""

from .registry import (
    CharacterRegistry,
    RegistryError,
    RevisionRequired,
    SourceConflict,
)
from .profiles import (
    CANONICAL_ACTION_IDS,
    RigCapabilityStore,
    capability_definition_hash,
    create_capability_record,
    create_rig_profile,
    create_validation_evidence,
)
from .resolver import CapabilityResolver
from .action_definitions import (
    ActionDefinitionStore,
    create_walk_action_definition,
    validate_action_definition,
)
from .adapter import (
    ADAPTER_ID,
    ADAPTER_VERSION,
    AdapterBindingError,
    AdapterContext,
    CharacterAdapterInterface,
    ReferenceLocalTransformAdapter,
    UnsupportedMotionPolicy,
)
from .expression_library import (
    EXPRESSION_LIBRARY,
    EXPRESSION_LIBRARY_VERSION,
    LEGACY_EXPRESSION_IDS,
    NEUTRAL_EXPRESSION_ID,
    SEMANTIC_EXPRESSION_IDS,
    expression_definition_hash,
    get_expression_definition,
    list_expression_definitions,
)
from .facial import (
    FACIAL_PROFILE_SCHEMA_VERSION,
    FacialCapabilityResolver,
    FacialProfileStore,
    create_facial_profile,
    validate_facial_profile,
)
from .viseme_library import (
    VISEME_IDS,
    VISEME_LIBRARY,
    VISEME_LIBRARY_VERSION,
    VisemeDefinition,
    get_viseme_definition,
    list_viseme_definitions,
    viseme_definition_hash,
)

__all__ = [
    "CANONICAL_ACTION_IDS",
    "ADAPTER_ID",
    "ADAPTER_VERSION",
    "ActionDefinitionStore",
    "AdapterBindingError",
    "AdapterContext",
    "CapabilityResolver",
    "CharacterRegistry",
    "CharacterAdapterInterface",
    "EXPRESSION_LIBRARY",
    "EXPRESSION_LIBRARY_VERSION",
    "FACIAL_PROFILE_SCHEMA_VERSION",
    "FacialCapabilityResolver",
    "FacialProfileStore",
    "LEGACY_EXPRESSION_IDS",
    "NEUTRAL_EXPRESSION_ID",
    "RegistryError",
    "ReferenceLocalTransformAdapter",
    "RigCapabilityStore",
    "RevisionRequired",
    "SourceConflict",
    "UnsupportedMotionPolicy",
    "VISEME_IDS",
    "VISEME_LIBRARY",
    "VISEME_LIBRARY_VERSION",
    "VisemeDefinition",
    "SEMANTIC_EXPRESSION_IDS",
    "capability_definition_hash",
    "create_capability_record",
    "create_facial_profile",
    "create_rig_profile",
    "create_validation_evidence",
    "create_walk_action_definition",
    "expression_definition_hash",
    "get_expression_definition",
    "get_viseme_definition",
    "list_expression_definitions",
    "list_viseme_definitions",
    "validate_action_definition",
    "validate_facial_profile",
    "viseme_definition_hash",
]
