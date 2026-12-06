{{ fullname | escape | underline }}

.. currentmodule:: {{ fullname }}

[code block removed]

Overview
--------

{% block functions %}
{% if functions %}

.. rubric:: Functions

[code block removed]

{% for function in functions %}
  {{ function }}
{%- endfor %}
{% endif %}
{% endblock %}

{% block classes %}
{% if classes %}

.. rubric:: Classes

[code block removed]

{% for class in classes %}
  {{ class }}
{%- endfor %}
{% endif %}
{% endblock %}

{% block exceptions %}
{% if exceptions %}

Exceptions
----------

[code block removed]

{% for exception in exceptions %}
  {{ exception }}
{%- endfor %}
{% endif %}
{% endblock %}

{% block functionapi %}
{% if functions %}

Functions
---------

{% for function in functions %}

[code block removed]


.. include:: {{fullname}}.{{function}}.examples
    :end-line: 3

.. include:: {{fullname}}.{{function}}.examples
    :start-line: 4

.. raw:: html

     <div style='clear:both'></div>


{%- endfor %}
{% endif %}
{% endblock %}

{% block classesapi %}
{% if classes %}

Classes
-------

{% for class in classes %}
[code block removed]

{%- endfor %}
{% endif %}
{% endblock %}
