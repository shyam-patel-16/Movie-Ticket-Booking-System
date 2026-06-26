import frappe

from frappe.client import get_count as original_get_count


@frappe.whitelist()
def get_count(doctype, filters=None, debug=False, cache=False):
    """
    Wrapper around frappe.client.get_count()

    ----------------------------------------------------
    PURPOSE
    ----------------------------------------------------
    Logs every get_count() call.

    Useful for:

    • Debugging API requests
    • Performance monitoring
    • Audit logging
    • Analytics

    ----------------------------------------------------
    RISKS
    ----------------------------------------------------
    Avoid changing business logic here because
    every API request using get_count()
    will pass through this wrapper.

    Excessive logging may impact performance.

    ----------------------------------------------------
    WHEN TO USE
    ----------------------------------------------------
    ✓ Logging
    ✓ Validation
    ✓ Monitoring

    Instead of changing core Frappe code.

    ----------------------------------------------------
    ALTERNATIVES

    • Server Scripts
    • Doc Events
    • Custom API Methods
    • Middleware
    """

    frappe.logger().info(
        f"GET COUNT -> {doctype} | Filters -> {filters}"
    )

    return original_get_count(
        doctype,
        filters,
        debug,
        cache
    )