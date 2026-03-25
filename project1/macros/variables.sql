{% macro learn_variables() %}
{% set your_name_jinja='Hengameh' %}
{{  log('hello ' ~ your_name_jinja ,info=True) }}
{% endmacro %}