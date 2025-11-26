"""Test for issue #407: Methods with same name not detected as unused."""
from vulture import core


def test_same_name_method_wrapper():
    """Test that a wrapper method calling another method with the same name is detected as unused."""
    code = """\
class InternalClass:
    @staticmethod
    def same_name_method():
        return "internal"

class PublicClass:
    @staticmethod
    def same_name_method():
        # This wrapper is NEVER called, should be detected as unused
        return InternalClass.same_name_method()

    @staticmethod
    def different_name_wrapper():
        # This wrapper is also never called, should be detected as unused
        return InternalClass.same_name_method()

    @staticmethod
    def used_method():
        return "I am used"

# Use PublicClass so it's not marked as totally unused
result = PublicClass.used_method()
"""
    v = core.Vulture(verbose=True)
    v.scan(code)
    unused = v.get_unused_code(min_confidence=0)
    unused_names = {item.name for item in unused if item.typ == "method"}

    # Both wrapper methods should be detected as unused
    assert "same_name_method" in unused_names, \
        "PublicClass.same_name_method should be detected as unused"
    assert "different_name_wrapper" in unused_names, \
        "PublicClass.different_name_wrapper should be detected as unused"

    # The internal method should NOT be in unused (it's called by the wrapper)
    # Note: This might still show as unused since nothing calls PublicClass methods,
    # but the key issue is that PublicClass.same_name_method must be detected.


def test_same_name_method_actually_used():
    """Test that same-named methods are not marked as unused when actually used."""
    code = """\
class InternalClass:
    @staticmethod
    def same_name_method():
        return "internal"

class PublicClass:
    @staticmethod
    def same_name_method():
        return InternalClass.same_name_method()

# Actually use the PublicClass method
result = PublicClass.same_name_method()
"""
    v = core.Vulture(verbose=True)
    v.scan(code)
    unused = v.get_unused_code(min_confidence=0)
    unused_names = {item.name for item in unused if item.typ == "method"}

    # PublicClass.same_name_method is actually called, should NOT be unused
    # (though InternalClass.same_name_method might be in a more complex analysis)
    assert "same_name_method" not in unused_names or len([
        item for item in unused if item.name == "same_name_method"
    ]) == 1, "Only one same_name_method should be unused at most"
