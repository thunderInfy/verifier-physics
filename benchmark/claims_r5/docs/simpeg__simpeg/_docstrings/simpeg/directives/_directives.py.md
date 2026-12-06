# Docstrings from simpeg/directives/_directives.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.directives._directives.InversionDirective (simpeg/directives/_directives.py, line 50)]
signature: class InversionDirective:

Base inversion directive class.

SimPEG directives initialize and update parameters used by the inversion algorithm;
e.g. setting the initial beta or updating the regularization. ``InversionDirective``
is a parent class responsible for connecting directives to the data misfit, regularization
and optimization defining the inverse problem.

Parameters
----------
inversion : simpeg.inversion.BaseInversion, None
    An SimPEG inversion object; i.e. an instance of :class:`simpeg.inversion.BaseInversion`.
dmisfit : simpeg.data_misfit.BaseDataMisfit, None
    A data data misfit; i.e. an instance of :class:`simpeg.data_misfit.BaseDataMisfit`.
reg : simpeg.regularization.BaseRegularization, None
    The regularization, or model objective function; i.e. an instance of :class:`simpeg.regularization.BaseRegularization`.
verbose : bool
    Whether or not to print debugging information.

[docstring: simpeg.directives._directives.InversionDirective.verbose (simpeg/directives/_directives.py, line 83)]
signature: def verbose(self):

Whether or not to print debugging information.

Returns
-------
bool

[docstring: simpeg.directives._directives.InversionDirective.inversion (simpeg/directives/_directives.py, line 97)]
signature: def inversion(self):

Inversion object associated with the directive.

Returns
-------
simpeg.inversion.BaseInversion
    The inversion associated with the directive.

[docstring: simpeg.directives._directives.InversionDirective.invProb (simpeg/directives/_directives.py, line 121)]
signature: def invProb(self):

Inverse problem associated with the directive.

Returns
-------
simpeg.inverse_problem.BaseInvProblem
    The inverse problem associated with the directive.

[docstring: simpeg.directives._directives.InversionDirective.opt (simpeg/directives/_directives.py, line 132)]
signature: def opt(self):

Optimization algorithm associated with the directive.

Returns
-------
simpeg.optimization.Minimize
    Optimization algorithm associated with the directive.

[docstring: simpeg.directives._directives.InversionDirective.reg (simpeg/directives/_directives.py, line 143)]
signature: def reg(self) -> BaseObjectiveFunction:

Regularization associated with the directive.

Returns
-------
simpeg.regularization.BaseRegularization
    The regularization associated with the directive.

[docstring: simpeg.directives._directives.InversionDirective.dmisfit (simpeg/directives/_directives.py, line 167)]
signature: def dmisfit(self) -> BaseObjectiveFunction:

Data misfit associated with the directive.

Returns
-------
simpeg.data_misfit.BaseDataMisfit
    The data misfit associated with the directive.

[docstring: simpeg.directives._directives.InversionDirective.survey (simpeg/directives/_directives.py, line 191)]
signature: def survey(self) -> list['BaseSurvey']:

Return survey for all data misfits

Assuming that ``dmisfit`` is always a ``ComboObjectiveFunction``,
return a list containing the survey for each data misfit; i.e.
[survey1, survey2, ...]

Returns
-------
list of simpeg.survey.Survey
    Survey for all data misfits.

[docstring: simpeg.directives._directives.InversionDirective.simulation (simpeg/directives/_directives.py, line 206)]
signature: def simulation(self) -> list['BaseSimulation']:

Return simulation for all data misfits.

Assuming that ``dmisfit`` is always a ``ComboObjectiveFunction``,
return a list containing the simulation for each data misfit; i.e.
[sim1, sim2, ...].

Returns
-------
list of simpeg.simulation.BaseSimulation
    Simulation for all data misfits.

[docstring: simpeg.directives._directives.InversionDirective.initialize (simpeg/directives/_directives.py, line 220)]
signature: def initialize(self):

Initialize inversion parameter(s) according to directive.

[docstring: simpeg.directives._directives.InversionDirective.endIter (simpeg/directives/_directives.py, line 224)]
signature: def endIter(self):

Update inversion parameter(s) according to directive at end of iteration.

[docstring: simpeg.directives._directives.InversionDirective.finish (simpeg/directives/_directives.py, line 228)]
signature: def finish(self):

Update inversion parameter(s) according to directive at end of inversion.

[docstring: simpeg.directives._directives.InversionDirective.validate (simpeg/directives/_directives.py, line 232)]
signature: def validate(self, directiveList=None):

Validate directive.

The `validate` method returns ``True`` if the directive and its location within
the directives list does not encounter conflicts. Otherwise, an appropriate error
message is returned describing the conflict.

Parameters
----------
directive_list : simpeg.directives.DirectiveList
    List of directives used in the inversion.

Returns
-------
bool
    Returns ``True`` if validated, otherwise an approriate error is returned.

[docstring: simpeg.directives._directives.DirectiveList (simpeg/directives/_directives.py, line 252)]
signature: class DirectiveList(object):

Directives list

SimPEG directives initialize and update parameters used by the inversion algorithm;
e.g. setting the initial beta or updating the regularization. ``DirectiveList`` stores
the set of directives used in the inversion algorithm.

Parameters
----------
*directives : simpeg.directives.InversionDirective
    Directives for the inversion.
inversion : simpeg.inversion.BaseInversion
    The inversion associated with the directives list.
debug : bool
    Whether to print debugging information.

[docstring: simpeg.directives._directives.DirectiveList.debug (simpeg/directives/_directives.py, line 282)]
signature: def debug(self):

Whether or not to print debugging information

Returns
-------
bool

[docstring: simpeg.directives._directives.DirectiveList.inversion (simpeg/directives/_directives.py, line 298)]
signature: def inversion(self):

Inversion object associated with the directives list.

Returns
-------
simpeg.inversion.BaseInversion
    The inversion associated with the directives list.

[docstring: simpeg.directives._directives.BaseBetaEstimator (simpeg/directives/_directives.py, line 344)]
signature: class BaseBetaEstimator(InversionDirective):

Base class for estimating initial trade-off parameter (beta).

This class has properties and methods inherited by directive classes which estimate
the initial trade-off parameter (beta). This class is not used directly to create
directives for the inversion.

Parameters
----------
beta0_ratio : float
    Desired ratio between data misfit and model objective function at initial beta iteration.
random_seed : None or :class:`~simpeg.typing.RandomSeed`, optional
    Random seed used for random sampling. It can either be an int,
    a predefined Numpy random number generator, or any valid input to
    ``numpy.random.default_rng``.

[docstring: simpeg.directives._directives.BaseBetaEstimator.beta0_ratio (simpeg/directives/_directives.py, line 379)]
signature: def beta0_ratio(self):

The estimated ratio is multiplied by this to obtain beta.

Returns
-------
float

[docstring: simpeg.directives._directives.BaseBetaEstimator.random_seed (simpeg/directives/_directives.py, line 395)]
signature: def random_seed(self):

Random seed to initialize with.

Returns
-------
int, numpy.random.Generator or None

[docstring: simpeg.directives._directives.BetaEstimateMaxDerivative (simpeg/directives/_directives.py, line 434)]
signature: class BetaEstimateMaxDerivative(BaseBetaEstimator):

Estimate initial trade-off parameter (beta) using largest derivatives.

The initial trade-off parameter (beta) is estimated by scaling the ratio
between the largest derivatives in the gradient of the data misfit and
model objective function. The estimated trade-off parameter is used to
update the **beta** property in the associated :class:`simpeg.inverse_problem.BaseInvProblem`
object prior to running the inversion. A separate directive is used for updating the
trade-off parameter at successive beta iterations; see :class:`BetaSchedule`.

Parameters
----------
beta0_ratio: float
    Desired ratio between data misfit and model objective function at initial beta iteration.
random_seed : None or :class:`~simpeg.typing.RandomSeed`, optional
    Random seed used for random sampling. It can either be an int,
    a predefined Numpy random number generator, or any valid input to
    ``numpy.random.default_rng``.

Notes
-----
Let :math:`\phi_d` represent the data misfit, :math:`\phi_m` represent the model
objective function and :math:`\mathbf{m_0}` represent the starting model. The first
model update is obtained by minimizing the a global objective function of the form:

.. math::
    \phi (\mathbf{m_0}) = \phi_d (\mathbf{m_0}) + \beta_0 \phi_m (\mathbf{m_0})

where :math:`\beta_0` represents the initial trade-off parameter (beta).

We define :math:`\gamma` as the desired ratio between the data misfit and model objective
functions at the initial beta iteration (defined by the 'beta0_ratio' input argument).
Here, the initial trade-off parameter is computed according to:

.. math::
    \beta_0 = \gamma \frac{| \nabla_m \phi_d (\mathbf{m_0}) |_{max}}{| \nabla_m \phi_m (\mathbf{m_0 + \delta m}) |_{max}}

where

.. math::
    \delta \mathbf{m} = \frac{m_{max}}{\mu_{max}} \boldsymbol{\mu}

and :math:`\boldsymbol{\mu}` is a set of independent samples from the
continuous uniform distribution between 0 and 1.

[docstring: simpeg.directives._directives.BetaEstimate_ByEig (simpeg/directives/_directives.py, line 504)]
signature: class BetaEstimate_ByEig(BaseBetaEstimator):

Estimate initial trade-off parameter (beta) by power iteration.

The initial trade-off parameter (beta) is estimated by scaling the ratio
between the largest eigenvalue in the second derivative of the data
misfit and the model objective function. The largest eigenvalues are estimated
using the power iteration method; see :func:`simpeg.utils.eigenvalue_by_power_iteration`.
The estimated trade-off parameter is used to update the **beta** property in the
associated :class:`simpeg.inverse_problem.BaseInvProblem` object prior to running the inversion.
Note that a separate directive is used for updating the trade-off parameter at successive
beta iterations; see :class:`BetaSchedule`.

Parameters
----------
beta0_ratio: float
    Desired ratio between data misfit and model objective function at initial beta iteration.
n_pw_iter : int
    Number of power iterations used to estimate largest eigenvalues.
random_seed : None or :class:`~simpeg.typing.RandomSeed`, optional
    Random seed used for random sampling. It can either be an int,
    a predefined Numpy random number generator, or any valid input to
    ``numpy.random.default_rng``.

Notes
-----
Let :math:`\phi_d` represent the data misfit, :math:`\phi_m` represent the model
objective function and :math:`\mathbf{m_0}` represent the starting model. The first
model update is obtained by minimizing the a global objective function of the form:

.. math::
    \phi (\mathbf{m_0}) = \phi_d (\mathbf{m_0}) + \beta_0 \phi_m (\mathbf{m_0})

where :math:`\beta_0` represents the initial trade-off parameter (beta).
Let :math:`\gamma` define the desired ratio between the data misfit and model
objective functions at the initial beta iteration (defined by the 'beta0_ratio' input argument).
Using the power iteration approach, our initial trade-off parameter is given by:

.. math::
    \beta_0 = \gamma \frac{\lambda_d}{\lambda_m}

where :math:`\lambda_d` as the largest eigenvalue of the Hessian of the data misfit, and
:math:`\lambda_m` as the largest eigenvalue of the Hessian of the model objective function.
For each Hessian, the largest eigenvalue is computed using power iteration. The input
parameter 'n_pw_iter' sets the number of power iterations used in the estimate.

For a description of the power iteration approach for estimating the larges eigenvalue,
see :func:`simpeg.utils.eigenvalue_by_power_iteration`.

[docstring: simpeg.directives._directives.BetaEstimate_ByEig.n_pw_iter (simpeg/directives/_directives.py, line 565)]
signature: def n_pw_iter(self):

Number of power iterations for estimating largest eigenvalues.

Returns
-------
int
    Number of power iterations for estimating largest eigenvalues.

[docstring: simpeg.directives._directives.BetaSchedule (simpeg/directives/_directives.py, line 605)]
signature: class BetaSchedule(InversionDirective):

Reduce trade-off parameter (beta) at successive iterations using a cooling schedule.

Updates the **beta** property in the associated :class:`simpeg.inverse_problem.BaseInvProblem`
while the inversion is running.
For linear least-squares problems, the optimization problem can be solved in a
single step and the cooling rate can be set to *1*. For non-linear optimization
problems, multiple steps are required obtain the minimizer for a fixed trade-off
parameter. In this case, the cooling rate should be larger than 1.

Parameters
----------
coolingFactor : float
    The factor by which the trade-off parameter is decreased when updated.
    The preexisting value of the trade-off parameter is divided by the cooling factor.
coolingRate : int
    Sets the number of successive iterations before the trade-off parameter is reduced.
    Use *1* for linear least-squares optimization problems. Use *2* for weakly non-linear
    optimization problems. Use *3* for general non-linear optimization problems.

[docstring: simpeg.directives._directives.BetaSchedule.coolingFactor (simpeg/directives/_directives.py, line 633)]
signature: def coolingFactor(self):

Beta is divided by this value every `coolingRate` iterations.

Returns
-------
float

[docstring: simpeg.directives._directives.BetaSchedule.coolingRate (simpeg/directives/_directives.py, line 649)]
signature: def coolingRate(self):

Cool after this number of iterations.

Returns
-------
int

[docstring: simpeg.directives._directives.AlphasSmoothEstimate_ByEig (simpeg/directives/_directives.py, line 674)]
signature: class AlphasSmoothEstimate_ByEig(InversionDirective):

Estimate the alphas multipliers for the smoothness terms of the regularization
as a multiple of the ratio between the highest eigenvalue of the
smallness term and the highest eigenvalue of each smoothness term of the regularization.
The highest eigenvalue are estimated through power iterations and Rayleigh quotient.

[docstring: simpeg.directives._directives.AlphasSmoothEstimate_ByEig.alpha0_ratio (simpeg/directives/_directives.py, line 701)]
signature: def alpha0_ratio(self):

the estimated Alpha_smooth is multiplied by this ratio (int or array).

Returns
-------
numpy.ndarray

[docstring: simpeg.directives._directives.AlphasSmoothEstimate_ByEig.n_pw_iter (simpeg/directives/_directives.py, line 717)]
signature: def n_pw_iter(self):

Number of power iterations for estimation.

Returns
-------
int

[docstring: simpeg.directives._directives.AlphasSmoothEstimate_ByEig.random_seed (simpeg/directives/_directives.py, line 731)]
signature: def random_seed(self):

Random seed to initialize with.

Returns
-------
int, numpy.random.Generator or None

[docstring: simpeg.directives._directives.ScalingMultipleDataMisfits_ByEig (simpeg/directives/_directives.py, line 827)]
signature: class ScalingMultipleDataMisfits_ByEig(InversionDirective):

For multiple data misfits only: multiply each data misfit term
by the inverse of its highest eigenvalue and then
normalize the sum of the data misfit multipliers to one.
The highest eigenvalue are estimated through power iterations and Rayleigh quotient.

[docstring: simpeg.directives._directives.ScalingMultipleDataMisfits_ByEig.chi0_ratio (simpeg/directives/_directives.py, line 854)]
signature: def chi0_ratio(self):

the estimated Alpha_smooth is multiplied by this ratio (int or array)

Returns
-------
numpy.ndarray

[docstring: simpeg.directives._directives.ScalingMultipleDataMisfits_ByEig.n_pw_iter (simpeg/directives/_directives.py, line 870)]
signature: def n_pw_iter(self):

Number of power iterations for estimation.

Returns
-------
int

[docstring: simpeg.directives._directives.ScalingMultipleDataMisfits_ByEig.random_seed (simpeg/directives/_directives.py, line 884)]
signature: def random_seed(self):

Random seed to initialize with

Returns
-------
int, numpy.random.Generator or None

[docstring: simpeg.directives._directives.JointScalingSchedule (simpeg/directives/_directives.py, line 950)]
signature: class JointScalingSchedule(InversionDirective):

For multiple data misfits only: rebalance each data misfit term
during the inversion when some datasets are fit, and others not
using the ratios of current misfits and their respective target.
It implements the strategy described in https://doi.org/10.1093/gji/ggaa378.

[docstring: simpeg.directives._directives.JointScalingSchedule.mode (simpeg/directives/_directives.py, line 969)]
signature: def mode(self):

The type of update to perform.

Returns
-------
{1, 2}

[docstring: simpeg.directives._directives.JointScalingSchedule.warmingFactor (simpeg/directives/_directives.py, line 983)]
signature: def warmingFactor(self):

Factor to adjust scaling of the data misfits by.

Returns
-------
float

[docstring: simpeg.directives._directives.JointScalingSchedule.chimax (simpeg/directives/_directives.py, line 999)]
signature: def chimax(self):

Maximum chi factor.

Returns
-------
float

[docstring: simpeg.directives._directives.JointScalingSchedule.chimin (simpeg/directives/_directives.py, line 1013)]
signature: def chimin(self):

Minimum chi factor.

Returns
-------
float

[docstring: simpeg.directives._directives.JointScalingSchedule.update_rate (simpeg/directives/_directives.py, line 1027)]
signature: def update_rate(self):

Will update the data misfit scalings after this many iterations.

Returns
-------
int

[docstring: simpeg.directives._directives.TargetMisfit (simpeg/directives/_directives.py, line 1092)]
signature: class TargetMisfit(InversionDirective):

... note:: Currently this target misfit is not set up for joint inversion.
Check out MultiTargetMisfits

[docstring: simpeg.directives._directives.TargetMisfit.target (simpeg/directives/_directives.py, line 1108)]
signature: def target(self):

The target value for the data misfit

Returns
-------
float

[docstring: simpeg.directives._directives.TargetMisfit.chifact (simpeg/directives/_directives.py, line 1124)]
signature: def chifact(self):

The a multiplier for the target data misfit value.

The target value is `chifact` times `phi_d_star`

Returns
-------
float

[docstring: simpeg.directives._directives.TargetMisfit.phi_d_star (simpeg/directives/_directives.py, line 1143)]
signature: def phi_d_star(self):

The target phi_d value for the data misfit.

The target value is `chifact` times `phi_d_star`

Returns
-------
float

[docstring: simpeg.directives._directives.MultiTargetMisfits.WeightsInTarget (simpeg/directives/_directives.py, line 1224)]
signature: def WeightsInTarget(self):

Whether to account for weights in the petrophysical misfit.

Returns
-------
bool

[docstring: simpeg.directives._directives.MultiTargetMisfits.chifact (simpeg/directives/_directives.py, line 1238)]
signature: def chifact(self):

The a multiplier for the target Geophysical data misfit value.

The target value is `chifact` times `phi_d_star`

Returns
-------
numpy.ndarray

[docstring: simpeg.directives._directives.MultiTargetMisfits.phi_d_star (simpeg/directives/_directives.py, line 1255)]
signature: def phi_d_star(self):

The target phi_d value for the Geophysical data misfit.

The target value is `chifact` times `phi_d_star`

Returns
-------
float

[docstring: simpeg.directives._directives.MultiTargetMisfits.chiSmall (simpeg/directives/_directives.py, line 1285)]
signature: def chiSmall(self):

The a multiplier for the target petrophysical misfit value.

The target value is `chiSmall` times `phi_ms_star`

Returns
-------
float

[docstring: simpeg.directives._directives.MultiTargetMisfits.phi_ms_star (simpeg/directives/_directives.py, line 1302)]
signature: def phi_ms_star(self):

The target value for the petrophysical data misfit.

The target value is `chiSmall` times `phi_ms_star`

Returns
-------
float

[docstring: simpeg.directives._directives.MultiTargetMisfits.TriggerSmall (simpeg/directives/_directives.py, line 1321)]
signature: def TriggerSmall(self):

Whether to trigger the smallness misfit test.

Returns
-------
bool

[docstring: simpeg.directives._directives.MultiTargetMisfits.TriggerTheta (simpeg/directives/_directives.py, line 1335)]
signature: def TriggerTheta(self):

Whether to trigger the GMM misfit test.

Returns
-------
bool

[docstring: simpeg.directives._directives.MultiTargetMisfits.ToleranceTheta (simpeg/directives/_directives.py, line 1349)]
signature: def ToleranceTheta(self):

Target value for the GMM misfit.

Returns
-------
float

[docstring: simpeg.directives._directives.MultiTargetMisfits.distance_norm (simpeg/directives/_directives.py, line 1363)]
signature: def distance_norm(self):

Distance norm to use for GMM misfit measure.

Returns
-------
float

[docstring: simpeg.directives._directives.MultiTargetMisfits.DM (simpeg/directives/_directives.py, line 1448)]
signature: def DM(self):

Whether the geophysical data misfit target was satisfied.

Returns
-------
bool

[docstring: simpeg.directives._directives.MultiTargetMisfits.CL (simpeg/directives/_directives.py, line 1458)]
signature: def CL(self):

Whether the petrophysical misfit target was satisified.

Returns
-------
bool

[docstring: simpeg.directives._directives.MultiTargetMisfits.DP (simpeg/directives/_directives.py, line 1468)]
signature: def DP(self):

Whether the GMM misfit was below the threshold.

Returns
-------
bool

[docstring: simpeg.directives._directives.MultiTargetMisfits.AllStop (simpeg/directives/_directives.py, line 1478)]
signature: def AllStop(self):

Whether all target misfit values have been met.

Returns
-------
bool

[docstring: simpeg.directives._directives.SaveEveryIteration (simpeg/directives/_directives.py, line 1648)]
signature: class SaveEveryIteration(InversionDirective, metaclass=ABCMeta):

SaveEveryIteration

This directive saves information at each iteration.

Parameters
----------
directory : pathlib.Path or str, optional
    The directory to store output information to, defaults to current directory.
name : str, optional
    Root of the filename to be saved, commonly this will get iteration specific
    details appended to it.
on_disk : bool, optional
    Whether this directive will save a log file to disk.

[docstring: simpeg.directives._directives.SaveEveryIteration.on_disk (simpeg/directives/_directives.py, line 1685)]
signature: def on_disk(self) -> bool:

Whether this object stores information to `file_abs_path`.

[docstring: simpeg.directives._directives.SaveEveryIteration.directory (simpeg/directives/_directives.py, line 1694)]
signature: def directory(self) -> pathlib.Path:

Directory to save results in.

Returns
-------
pathlib.Path

[docstring: simpeg.directives._directives.SaveEveryIteration.name (simpeg/directives/_directives.py, line 1716)]
signature: def name(self) -> str:

Root of the filename to be saved.

Returns
-------
str

[docstring: simpeg.directives._directives.SaveEveryIteration._mkdir_and_check_output_file (simpeg/directives/_directives.py, line 1744)]
signature: def _mkdir_and_check_output_file(self, should_exist=False):

Use this to ensure a directory exists, and to check if file_abs_path exists.
Issues a warning if the output file exists but should not,
or if it doesn't exist but does.

Parameters
----------
should_exist : bool, optional
    Whether file_abs_path should exist.

[docstring: simpeg.directives._directives.SaveEveryIteration.file_abs_path (simpeg/directives/_directives.py, line 1774)]
signature: def file_abs_path(self) -> pathlib.Path:

The absolute path to the saved output file.

Returns
-------
pathlib.Path

[docstring: simpeg.directives._directives.SaveModelEveryIteration (simpeg/directives/_directives.py, line 1783)]
signature: class SaveModelEveryIteration(SaveEveryIteration):

Saves the inversion model at the end of every iteration to a directory

Parameters
----------
directory : pathlib.Path or str, optional
    The directory to store output information to, defaults to current directory.
name : str, optional
    Root of the filename to be saved, defaults to ``'InversionModel'``

Notes
-----

This directive saves the model as a numpy array at each iteration. The
default directory is the current directory and the models are saved as
`name` + ``'_YYYY-MM-DD-HH-MM_iter.npy'``

[docstring: simpeg.directives._directives.SaveModelEveryIteration.on_disk (simpeg/directives/_directives.py, line 1819)]
signature: def on_disk(self) -> bool:

This class always saves to disk.

Returns
-------
bool

[docstring: simpeg.directives._directives.SaveModelEveryIteration.on_disk (simpeg/directives/_directives.py, line 1829)]
signature: def on_disk(self, value):

This class always saves to disk.

[docstring: simpeg.directives._directives.SaveOutputEveryIteration (simpeg/directives/_directives.py, line 1846)]
signature: class SaveOutputEveryIteration(SaveEveryIteration):

Keeps track of the objective function values.

Parameters
----------
on_disk : bool, optional
    Whether this directive additionally stores the log to a text file.
directory : pathlib.Path, optional
    The directory to store output information to if `on_disk`, defaults to current directory.
name : str, optional
    The root name of the file to save to, will append the inversion start time to this value.

[docstring: simpeg.directives._directives.SaveOutputEveryIteration.file_abs_path (simpeg/directives/_directives.py, line 1891)]
signature: def file_abs_path(self) -> pathlib.Path | None:

The absolute path to the saved log file.

[docstring: simpeg.directives._directives.SaveOutputDictEveryIteration (simpeg/directives/_directives.py, line 2087)]
signature: class SaveOutputDictEveryIteration(SaveEveryIteration):

Saves inversion parameters to a dictionary at every iteration.

At the end of every iteration, information about the current iteration is
saved to the `outDict` property of this object.

Parameters
----------
on_disk : bool, optional
    Whether to also save the parameters to an `npz` file at the end of each iteration.
directory : pathlib.Path or str, optional
    Directory to save inversion parameters to if `on_disk`, defaults to current directory.
name : str, optional
    Root name of the output file. The inversion start time and the iteration are appended to this.

[docstring: simpeg.directives._directives.UpdatePreconditioner (simpeg/directives/_directives.py, line 2170)]
signature: class UpdatePreconditioner(InversionDirective):

Create a Jacobi preconditioner for the linear problem

[docstring: simpeg.directives._directives.UpdatePreconditioner.update_every_iteration (simpeg/directives/_directives.py, line 2180)]
signature: def update_every_iteration(self):

Whether to update the preconditioner at every iteration.

Returns
-------
bool

[docstring: simpeg.directives._directives.Update_Wj (simpeg/directives/_directives.py, line 2253)]
signature: class Update_Wj(InversionDirective):

Create approx-sensitivity base weighting using the probing method

[docstring: simpeg.directives._directives.Update_Wj.k (simpeg/directives/_directives.py, line 2264)]
signature: def k(self):

Number of probing cycles for the estimator.

Returns
-------
int

[docstring: simpeg.directives._directives.Update_Wj.itr (simpeg/directives/_directives.py, line 2280)]
signature: def itr(self):

Which iteration to update the sensitivity.

Will always update if `None`.

Returns
-------
int or None

[docstring: simpeg.directives._directives.UpdateSensitivityWeights (simpeg/directives/_directives.py, line 2314)]
signature: class UpdateSensitivityWeights(InversionDirective):

Sensitivity weighting for linear and non-linear least-squares inverse problems.

This directive computes the root-mean squared sensitivities for the forward
simulation(s) attached to the inverse problem, then truncates and scales the result
to create cell weights which are applied in the regularization.

.. important::

    This directive **requires** that the map for the regularization function is
    either :class:`simpeg.maps.Wires` or :class:`simpeg.maps.IdentityMap`. In other
    words, the sensitivity weighting cannot be applied for parametric inversion. In
    addition, the simulation(s) connected to the inverse problem **must** have
    a ``getJ`` or ``getJtJdiag`` method.

.. important::

    This directive **must** be placed before any directives which update the
    preconditioner for the inverse problem (i.e. :class:`UpdatePreconditioner`), and
    **must** be before any directives that estimate the starting trade-off parameter
    (i.e. :class:`BetaEstimate_ByEig` and :class:`BetaEstimateMaxDerivative`).

Parameters
----------
every_iteration : bool
    When ``True``, update sensitivity weighting at every model update; non-linear problems.
    When ``False``, create sensitivity weights for starting model only; linear problems.
threshold_value : float
    Threshold value for smallest weighting value.
threshold_method : {'amplitude', 'global', 'percentile'}
    Threshold method for how `threshold_value` is applied:

    - amplitude:
        The smallest root-mean squared sensitivity is a fractional percent of the
        largest value; must be between 0 and 1.
    - global:
        The ``threshold_value`` is added to the cell weights prior to normalization;
        must be greater than 0.
    - percentile:
        The smallest root-mean squared sensitivity is set using percentile
        threshold; must be between 0 and 100.

normalization_method : {'maximum', 'min_value', None}
    Normalization method applied to sensitivity weights.

    Options are:

    - maximum:
        Sensitivity weights are normalized by the largest value such that the
        largest weight is equal to 1.
    - minimum:
        Sensitivity weights are normalized by the smallest value, after
        thresholding, such that the smallest weights are equal to 1.
    - ``None``:
        Normalization is not applied.

Notes
-----
Let :math:`\mathbf{J}` represent the Jacobian. To create sensitivity weights, root-mean squared (RMS) sensitivities
:math:`\mathbf{s}` are computed by summing the squares of the rows of the Jacobian:

.. math::
    \mathbf{s} = \Bigg [ \sum_i \, \mathbf{J_{i, \centerdot }}^2 \, \Bigg ]^{1/2}

The dynamic range of RMS sensitivities can span many orders of magnitude. When computing sensitivity
weights, thresholding is generally applied to set a minimum value.

**Thresholding:**

If **global** thresholding is applied, we add a constant :math:`\tau` to the RMS sensitivities:

.. math::
    \mathbf{\tilde{s}} = \mathbf{s} + \tau

In the case of **percentile** thresholding, we let :math:`s_{\%}` represent a given percentile.
Thresholding to set a minimum value is applied as follows:

.. math::
    \tilde{s}_j = \begin{cases}
    s_j \;\; for \;\; s_j \geq s_{\%} \\
    s_{\%} \;\; for \;\; s_j < s_{\%}
    \end{cases}

If **absolute** thresholding is applied, we define :math:`\eta` as a fractional percent.
In this case, thresholding is applied as follows:

.. math::
    \tilde{s}_j = \begin{cases}
    s_j \;\; for \;\; s_j \geq \eta s_{max} \\
    \eta s_{max} \;\; for \;\; s_j < \eta s_{max}
    \end{cases}

[docstring: simpeg.directives._directives.UpdateSensitivityWeights.every_iteration (simpeg/directives/_directives.py, line 2425)]
signature: def every_iteration(self):

Update sensitivity weights when model is updated.

When ``True``, update sensitivity weighting at every model update; non-linear problems.
When ``False``, create sensitivity weights for starting model only; linear problems.

Returns
-------
bool

[docstring: simpeg.directives._directives.UpdateSensitivityWeights.threshold_value (simpeg/directives/_directives.py, line 2442)]
signature: def threshold_value(self):

Threshold value used to set minimum weighting value.

The way thresholding is applied to the weighting model depends on the
`threshold_method` property. The choices for `threshold_method` are:

    - global:
        `threshold_value` is added to the cell weights prior to normalization; must be greater than 0.
    - percentile:
        `threshold_value` is a percentile cutoff; must be between 0 and 100
    - amplitude:
        `threshold_value` is the fractional percent of the largest value; must be between 0 and 1


Returns
-------
float

[docstring: simpeg.directives._directives.UpdateSensitivityWeights.threshold_method (simpeg/directives/_directives.py, line 2467)]
signature: def threshold_method(self):

Threshold method for how `threshold_value` is applied:

    - global:
        `threshold_value` is added to the cell weights prior to normalization; must be greater than 0.
    - percentile:
        the smallest root-mean squared sensitivity is set using percentile threshold; must be between 0 and 100
    - amplitude:
        the smallest root-mean squared sensitivity is a fractional percent of the largest value; must be between 0 and 1


Returns
-------
str

[docstring: simpeg.directives._directives.UpdateSensitivityWeights.normalization_method (simpeg/directives/_directives.py, line 2491)]
signature: def normalization_method(self):

Normalization method applied to sensitivity weights.

Options are:

    - ``None``
        normalization is not applied
    - maximum:
        sensitivity weights are normalized by the largest value such that the largest weight is equal to 1.
    - minimum:
        sensitivity weights are normalized by the smallest value, after thresholding, such that the smallest weights are equal to 1.

Returns
-------
None, str

[docstring: simpeg.directives._directives.UpdateSensitivityWeights.initialize (simpeg/directives/_directives.py, line 2518)]
signature: def initialize(self):

Compute sensitivity weights upon starting the inversion.

[docstring: simpeg.directives._directives.UpdateSensitivityWeights.endIter (simpeg/directives/_directives.py, line 2529)]
signature: def endIter(self):

Execute end of iteration.

[docstring: simpeg.directives._directives.UpdateSensitivityWeights.update (simpeg/directives/_directives.py, line 2535)]
signature: def update(self):

Update sensitivity weights

[docstring: simpeg.directives._directives.UpdateSensitivityWeights.validate (simpeg/directives/_directives.py, line 2594)]
signature: def validate(self, directiveList):

Validate directive against directives list.

The ``UpdateSensitivityWeights`` directive impacts the regularization by applying
cell weights. As a result, its place in the :class:`DirectivesList` must be
before any directives which update the preconditioner for the inverse problem
(i.e. :class:`UpdatePreconditioner`), and must be before any directives that
estimate the starting trade-off parameter (i.e. :class:`EstimateBeta_ByEig`
and :class:`EstimateBetaMaxDerivative`).


Returns
-------
bool
    Returns ``True`` if validation passes. Otherwise, an error is thrown.

[docstring: simpeg.directives._directives.ProjectSphericalBounds (simpeg/directives/_directives.py, line 2632)]
signature: class ProjectSphericalBounds(InversionDirective):

Trick for spherical coordinate system.
Project :math:`\theta` and :math:`\phi` angles back to :math:`[-\pi,\pi]`
using back and forth conversion.
spherical->cartesian->spherical
