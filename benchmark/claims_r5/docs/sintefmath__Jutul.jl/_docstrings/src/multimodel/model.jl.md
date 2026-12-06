# Docstrings from src/multimodel/model.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: update_cross_terms! (src/multimodel/model.jl, line 794)]
signature: function update_cross_terms!(

    update_cross_terms!(storage, model, dt;
        targets = submodels_symbols(model),
        sources = submodels_symbols(model), do_sync = true)

Evaluate matching cross terms and synchronize the multimodel backend by
default. Pass `do_sync=false` when the caller will synchronize after launching
additional backend work.

[docstring: synchronize_cross_term_states! (src/multimodel/model.jl, line 860)]
signature: function synchronize_cross_term_states!(

    synchronize_cross_term_states!(storage, model; state, state0, parameters)

Queue the state required by mixed `AssembleOnDevice` and
`SolveFullyOnDevice` cross terms. Returns `true` when a device-to-host
copy must finish before evaluating host cross terms.

[docstring: synchronize_host_equations! (src/multimodel/model.jl, line 909)]
signature: function synchronize_host_equations!(storage, model::MultiModel)

    synchronize_host_equations!(storage, model)

Queue host-evaluated equations for backend assembly after host equation
updates, forces, and boundary conditions have completed.

[docstring: transfer_cross_term_evaluation! (src/multimodel/model.jl, line 928)]
signature: function transfer_cross_term_evaluation!(storage, model::MultiModel)

    transfer_cross_term_evaluation!(storage, model)

Transfer cross terms evaluated on the host to their preallocated backend
storage. The transfer is queued after all cross-term forces have been applied.

[docstring: update_before_step_multimodel_backend! (src/multimodel/model.jl, line 1404)]
signature: function update_before_step_multimodel_backend!(

    update_before_step_multimodel_backend!(storage, model,
        backend_storage, backend_model, submodel, dt, forces, label; kwarg...)

Backend-aware variant of `update_before_step_multimodel!`. `storage` and `model`
are the selected evaluation view, while `backend_storage` and `backend_model`
are the simulator's preallocated backend objects. The default implementation
delegates to the ordinary hook.
