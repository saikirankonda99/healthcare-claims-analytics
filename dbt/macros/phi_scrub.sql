{# Hash PII/PHI columns consistently across the pipeline #}
{% macro phi_scrub(column_name) %}
    md5(coalesce({{ column_name }}, ''))
{% endmacro %}
