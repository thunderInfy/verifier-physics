# Docstrings from src/Postprocess/Postprocess_3_Q-criterion.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: Qcriterion (src/Postprocess/Postprocess_3_Q-criterion.jl, line 32)]
signature: function Qcriterion(inputfield; name::String =  "Q-criterion", start::Union{Real,Nothing}=nothing, stop::Union{Real,Nothing}=nothing,update_interval::Union{Real,Nothing}=nothing)

    Qcriterion(
    #required arguments
    model.momentum.U; 

    #optional keyword arguments
    start::Union{Real,Nothing},
    stop::Union{Real,Nothing},
    update_interval::Union{Real,Nothing})
Constructor to allocate memory to store the Q-criterion over the calculation window. Once created, should be passed to the `Configuration` object as an argument with keyword `postprocess`

# Input arguments 
- `field`, must be `model.momentum.U`

# Optional arguments
- `start::Union{Real,Nothing}` optional keyword which specifies the start of the Q-criterion calculation window, for **steady** simulations, this is in **iterations**, for **transient** simulations it is in **flow time**.   
- `stop::Union{Real,Nothing}` optional keyword which specifies the end iteration/time of the Q-criterion calculation window. Default value is the last iteration/timestep. 
- `update_interval::Union{Real,Nothing}` optional keyword which specifies how often the Q-criterion is updated and stored (default value is 1 i.e Q-criterion updates every timestep/iteration). Note that the frequency of writing the post-processed fields is specified by the `write_interval` in `Configuration`. 

Q is only computed inside the window. Outside it the stored field keeps its last computed value (zero before `start`), and that value is what the post-processed output files contain.
