.. _documentation:

Documentation
-------------

Documentation helps others use your code! Please document new contributions.
SimPEG tries to follow the `numpydoc` style of docstrings (check out the
`style guide <https://numpydoc.readthedocs.io/en/latest/format.html>`_).
SimPEG then uses `sphinx <https://www.sphinx-doc.org/>`_ to build the documentation.
When documenting a new class or function, please include a description
(with math if it solves an equation), inputs, outputs and preferably a small example.

For example:

[code block removed]



Building the documentation
~~~~~~~~~~~~~~~~~~~~~~~~~~

You can build the documentation pages locally to see how the new changes will
look. First, make sure that you have :ref:`created and activated an environment
<setting-up-environment>` with simpeg installed in it. Then, navigate to the
``docs`` folder:

.. code:: bash

    cd docs

And run the following to build the docs:

.. code:: bash

    make html

.. note::

   This command will build all documentation pages, including all the examples
   and tutorials. Running the examples might take considerable amount of time.

   If you want to build the docs, but avoid running the examples, you can
   alternatively run:

   .. code:: bash

       make html-noplot

Serving the documentation locally
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Once the documentation is built, you can view it using the following
command (make sure you are in the ``docs`` directory):

.. code:: bash

    make serve

It will automatically serve the docs and you can see them in your browser.

Alternatively, you can open your file manager and open the ``index.html`` file
in the ``docs/_build/html`` folder.
