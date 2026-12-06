# Ray: A Distributed Framework for Emerging AI Applications: Detailed Notes

**Authors:** Philipp Moritz*, Robert Nishihara*, Stephanie Wang, Alexey Tumanov, Richard Liaw, Eric Liang, Melih Elibol, Zongheng Yang, William Paul, Michael I. Jordan, Ion Stoica (UC Berkeley). *\*equal contribution*
**Published in:** *13th USENIX Symposium on Operating Systems Design and Implementation (OSDI '18)*, 8-10 October 2018, Carlsbad, CA, USA, pp. 561-577
**ISBN:** 978-1-939133-08-3
**URL:** https://www.usenix.org/conference/osdi18/presentation/nishihara
**Code:** https://github.com/ray-project/ray (`pip install ray`)
**Funding:** NSF CISE Expeditions CCF-1730628, NSF DGE-1106400, plus industry gifts
**Page numbers below** refer to the PDF you uploaded (page 1 is the USENIX cover; the printed paper page = PDF page + 559).

---

## 0. One-Paragraph Summary

Emerging AI applications, especially **reinforcement learning (RL)**, tightly couple **training, serving (policy inference) and simulation** in one loop, and they need **millions of tiny, heterogeneous, dynamically created tasks per second at millisecond latency**. No existing system did that, so people built one-off systems. **Ray** is a general-purpose cluster framework with **one unified API for stateless tasks and stateful actors**, run on **one dynamic task-graph execution engine**. Two design choices give it scale and fault tolerance: **(1) a Global Control Store (GCS), a sharded, chain-replicated key-value store that holds *all* control state so every other component can be stateless**, and **(2) a bottom-up distributed scheduler** (local scheduler first, global scheduler only when needed). Results: **linear scaling to over 1.8 million tasks/s on 100 nodes**, allreduce faster than OpenMPI, training that matches Horovod, serving faster than Clipper, and RL algorithms (ES, PPO) that match or beat custom systems.

---

## 1. Pages 2-3: Abstract and Introduction

### 1.1 The abstract in one list
- Next-generation AI applications **continuously interact with the environment and learn from it**.
- They impose new demands on **performance and flexibility**.
- Ray offers a **unified interface for task-parallel and actor-based computation**, supported by **a single dynamic execution engine**.
- For performance: a **distributed scheduler** and a **distributed, fault-tolerant store** for control state.
- Headline results: **scaling beyond 1.8 million tasks per second** and **better performance than specialized systems** on several RL applications.

### 1.2 The story of the introduction
1. **Big Data era:** frameworks for **batch** (MapReduce, Spark, Dryad), **streaming** (Flink, Naiad, Storm) and **graph** (GraphLab, Pregel, GraphX) processing.
2. **Supervised learning era:** deep-learning frameworks (**TensorFlow, MXNet, PyTorch**) that use GPUs/TPUs to cut **batch training time**.
3. **But AI is broader than supervised learning.** Emerging apps must:
   - operate in **dynamic environments** and react to changes
   - take **sequences of actions** toward long-term goals
   - **explore** as well as exploit
4. These needs are naturally framed as **reinforcement learning**: learning to operate in an uncertain environment from **delayed and limited feedback**. Examples: **AlphaGo**, dialogue systems, UAVs, robotic manipulation.

### 1.3 What an RL application needs
The central goal: learn a **policy**, a mapping from **environment state to action**. This needs three capabilities:
1. **Simulation** to evaluate policies and see long-term consequences of action sequences.
2. **Distributed training** to improve the policy from simulation or real-world data.
3. **Serving** the policy in interactive closed-loop and open-loop control.

### 1.4 The resulting systems requirements
| Requirement | Meaning |
|---|---|
| **Fine-grained computation** | Actions in **milliseconds**, vast numbers of simulations |
| **Heterogeneity in time** | A simulation may take **milliseconds or hours** |
| **Heterogeneity in resources** | **GPUs** for training, **CPUs** for simulation |
| **Dynamic execution** | Simulation results **change future computations** |

Bottom line: a **dynamic computation framework handling millions of heterogeneous tasks per second at millisecond latencies**.

### 1.5 Why existing systems fall short

| System type | Examples | Gap (per the paper) |
|---|---|---|
| **Bulk-synchronous parallel (BSP)** | MapReduce, Spark, Dryad | No fine-grained simulation or policy serving |
| **Task-parallel** | CIEL, Dask | Little support for distributed training and serving |
| **Streaming** | Naiad, Storm | Same limitation |
| **Deep-learning frameworks** | TensorFlow, MXNet | Do not naturally support simulation and serving |
| **Model-serving systems** | TensorFlow Serving, Clipper | Support **neither training nor simulation** |

- **Stitching systems together** (Horovod for training + Clipper for serving + CIEL for simulation) is **untenable** because the components are **tightly coupled**.
- So researchers build **one-off systems** (refs 58, 41, 54, 44, 49, 5), pushing **scheduling, fault tolerance and data movement** onto every application.

### 1.6 What Ray is
- A **general-purpose cluster-computing framework** for simulation, training and serving in RL.
- Workloads range from **lightweight stateless** (simulation) to **long-running stateful** (training).
- **Tasks:** dynamic load balancing of simulations, large inputs (images, video), recovery from failures.
- **Actors:** stateful computation such as model training, and shared mutable state (e.g. a **parameter server**).
- Both on top of **one highly scalable, fault-tolerant dynamic execution engine**.
- **Two components Ray distributes** that are usually centralized: **(1) the task scheduler** and **(2) the metadata store** (computation lineage + object directory).
- Fault tolerance: **lineage-based** for tasks and actors, **replication-based** for the metadata store.

### 1.7 What Ray is *not* (the paper is explicit)
- **Not a replacement for Clipper / TF Serving**: those handle model management, testing, composition.
- **Not a replacement for Spark**: it lacks rich functionality such as **straggler mitigation and query optimization**.

### 1.8 Contributions
1. The **first distributed framework that unifies training, simulation and serving**.
2. **Unified actor and task-parallel abstractions** on a dynamic task execution engine.
3. A **design principle: control state in a sharded metadata store, every other component stateless**.
4. A **bottom-up distributed scheduling strategy**.

---

## 2. Pages 3-4: Motivation and Requirements

### 2.1 The RL loop (Figure 1)
- An **agent** interacts repeatedly with an **environment**. It chooses an **action**, receives a new **state/observation** and a **reward**.
- The agent's goal: learn a **policy** that maximizes reward.
- **Trajectory:** a sequence of **(state, reward)** tuples produced by the current policy.
- The three coupled workloads: **Training** (policy improvement, e.g. SGD), **Serving** (policy evaluation), **Simulation** (the environment).

### 2.2 Typical RL pseudocode (Figure 2)
```
rollout(policy, environment):                 # evaluate the policy
    trajectory = []
    state = environment.initial_state()
    while not environment.has_terminated():
        action = policy.compute(state)                 # Serving
        state, reward = environment.step(action)       # Simulation
        trajectory.append(state, reward)
    return trajectory

train_policy(environment):                    # improve it iteratively
    policy = initial_policy()
    while policy has not converged:
        trajectories = [rollout(policy, environment) for i in 1..k]
        policy = policy.update(trajectories)           # Training
    return policy
```
- Two-step process: **(1) policy evaluation** (generate trajectories) and **(2) policy improvement** (update in the direction of the reward-maximizing gradient).

### 2.3 The three workloads
| Workload | What it does | What matters |
|---|---|---|
| **Training** | Runs **SGD**, often distributed; uses **allreduce** or a **parameter server** [32] | Throughput, GPU use |
| **Serving** | Uses the trained policy to pick an action from the current state | **Minimize latency**, maximize decisions/sec; load balanced across nodes |
| **Simulation** | Evaluates policies; RL is **not sample-efficient enough** to rely only on the real world | Durations vary from **a few ms** (a chess move) to **minutes** (a self-driving environment) |

**Key point:** in supervised learning, training and serving can be handled by **different systems**. In RL **all three are tightly coupled with stringent latency requirements between them**, so stitching systems together has **prohibitive data movement and latency**.

### 2.4 The three requirements on the framework
1. **Fine-grained, heterogeneous computations:** milliseconds to hours; CPUs, GPUs, TPUs.
2. **Flexible computation model:** needs **both stateless and stateful** work.
   - **Stateless:** runs anywhere, easy load balancing, move computation to data. Good for **simulation and data processing**.
   - **Stateful:** good for **parameter servers**, repeated computation on **GPU-backed data**, **third-party simulators that don't expose state**.
3. **Dynamic execution:** completion order is unknown (e.g. which simulation finishes first) and **results determine future computation** (more simulations or not).

### 2.5 Two final comments
- **Must handle millions of tasks/sec.** Footnote math: 5 ms single-core tasks on 200 nodes x 32 cores gives (1 s / 5 ms) x 32 x 200 = **1.28M tasks/sec**.
- Not meant to implement **neural networks or simulators from scratch**. It should **integrate with existing simulators** (OpenAI Gym, DeepMind Lab, MuJoCo) and **DL frameworks** (TensorFlow, MXNet, PyTorch, Caffe).

---

## 3. Pages 5-6: Programming and Computation Model

Ray uses a **dynamic task graph** model: the app is a **graph of dependent tasks that evolves during execution**. On top of it Ray offers **both actors and task-parallel programming**. This unification is what separates it from **CIEL** (tasks only) and **Orleans / Akka** (actors mainly).

### 3.1 Programming model

#### Table 1: The Ray API
| Call | Meaning | Blocking? |
|---|---|---|
| `futures = f.remote(args)` | Execute function `f` remotely; takes objects **or futures** as input; returns futures | **Non-blocking** |
| `objects = ray.get(futures)` | Get the values for futures | **Blocking** |
| `ready = ray.wait(futures, k, timeout)` | Return futures that completed as soon as **k have finished or timeout expires** | Blocks up to k/timeout |
| `actor = Class.remote(args)` | Instantiate a class as a **remote actor**, return a handle | Non-blocking |
| `futures = actor.method.remote(args)` | Call a method on the remote actor | Non-blocking |

#### Tasks
- A task = execution of a **remote function on a stateless worker**.
- Invoking it **returns a future immediately**.
- Futures can be passed to other remote functions **without waiting**, which expresses **parallelism while capturing data dependencies**.
- Remote functions operate on **immutable objects** and must be **stateless and side-effect free**, so outputs depend only on inputs. This implies **idempotence**, so **fault tolerance = just re-execute**.

#### Actors
- An actor = **stateful computation**. Methods are invoked remotely and **executed serially**.
- A method call is like a task but runs on a **stateful worker**.
- A **handle** can be passed to other actors or tasks so they can call its methods.

#### Table 2: Tasks vs actors
| Tasks (stateless) | Actors (stateful) |
|---|---|
| **Fine-grained** load balancing | **Coarse-grained** load balancing |
| Support for **object locality** | Poor locality support |
| High overhead for **small updates** | Low overhead for small updates |
| **Efficient failure handling** | Overhead from **checkpointing** |

- Tasks win on **load-aware scheduling per task**, **data locality** (run where the inputs are) and **low recovery overhead** (no checkpoint).
- Actors win on **fine-grained updates** (internal state, no serialization/deserialization). Uses: **parameter servers**, **GPU-based iterative training**, wrapping **third-party simulators and opaque handles** that are hard to serialize.

#### Three API extensions beyond basic tasks
1. **`ray.wait()`**: wait for the **first k results** (handles heterogeneous durations) instead of all.
2. **Resource requirements** per task/actor (e.g. GPUs) so the scheduler can manage heterogeneity.
3. **Nested remote functions**: remote functions can call remote functions. Also **critical for scalability** since many processes can submit tasks in a distributed way.

### 3.2 Computation model

Execution is **automatically triggered when inputs become available** (dynamic task graph [21]).

#### The user program (Figure 3, the RL pseudocode in Ray)
```python
@ray.remote
def create_policy():
    # Initialize the policy randomly.
    return policy

@ray.remote(num_gpus=1)
class Simulator(object):
    def __init__(self):
        self.env = Environment()                 # shared by all methods of this actor
    def rollout(self, policy, num_steps):
        observations = []
        observation = self.env.current_state()
        for _ in range(num_steps):
            action = policy(observation)
            observation = self.env.step(action)
            observations.append(observation)
        return observations

@ray.remote(num_gpus=2)
def update_policy(policy, *rollouts):
    # Update the policy.
    return policy

@ray.remote
def train_policy():
    policy_id = create_policy.remote()
    simulators = [Simulator.remote() for _ in range(10)]      # 10 actors
    for _ in range(100):                                      # 100 training steps
        rollout_ids = [s.rollout.remote(policy_id) for s in simulators]
        policy_id = update_policy.remote(policy_id, *rollout_ids)
    return ray.get(policy_id)
```
- Notice: `train_policy` is itself a **remote function that spawns other remote work** (nested tasks), `policy_id` and `rollout_ids` are **futures**, and `num_gpus` declares **resources**.

#### The task graph (Figure 4)
**Node types:** **data objects** and **tasks** (remote function invocations and actor method calls).

| Edge type | Meaning |
|---|---|
| **Data edge** | Dependency between objects and tasks. Task T to object D if D is an output of T; D to T if D is an input |
| **Control edge** | From **nested remote calls**: T1 to T2 if task T1 invokes T2 |
| **Stateful edge** | Added for **actors**: if method Mj is called right after Mi **on the same actor**, add an edge Mi to Mj |

- Methods on the same actor form a **chain of stateful edges**, capturing **invocation order**.
- Stateful edges **embed actors in an otherwise stateless task graph** and capture the implicit dependency on shared actor state.
- They also let Ray **track lineage uniformly** and **reconstruct lost data whether it came from a function or an actor method** (Section 4.2.3).

---

## 4. Pages 6-9: Architecture

Two layers: **(1) application layer** (implements the API) and **(2) system layer** (scalability and fault tolerance) (Figure 5).

### 4.1 Application layer: three process types
| Process | Role |
|---|---|
| **Driver** | Runs the **user program** |
| **Worker** | **Stateless** process that executes tasks. Started automatically by the system. Remote functions are **auto-published to all workers**. Runs tasks **serially**, no local state across tasks |
| **Actor** | **Stateful** process that runs only the methods it exposes. **Explicitly instantiated** by a worker or driver. Methods run **serially**, each depending on the state left by the previous one |

### 4.2 System layer: three components
All **horizontally scalable and fault-tolerant**: **(1) Global Control Store, (2) distributed scheduler, (3) distributed object store.**

### 4.2.1 Global Control Store (GCS)
- Maintains the **entire control state** of the system. "A unique feature of our design."
- At its core: a **key-value store with pub-sub**.
- **Sharded** for scale; **per-shard chain replication [61]** for fault tolerance.
- **Tables in Figure 5:** **Object Table, Task Table, Function Table, Event Logs.**

**Why it exists (two reasons):**
1. **Fault tolerance:** you need lineage. Existing systems store lineage on **one node** (master/driver), fine for coarse-grained work but **not scalable for fine-grained dynamic workloads** like simulation. So Ray **decouples durable lineage storage** from other components.
2. **Low latency:** many systems store **object locations and sizes in a centralized scheduler**, which puts the scheduler on the **critical path** of every object transfer. That is **prohibitively expensive for allreduce**. Ray stores **object metadata in the GCS**, fully **decoupling task dispatch from task scheduling**.

**Payoff:**
- **Every component can be stateless.** On failure, components **restart and read lineage from the GCS**.
- Object store and scheduler **scale independently**.
- Easy to build **debugging, profiling and visualization tools** (Web UI, profiling tools, error diagnosis in Figure 5).

### 4.2.2 Bottom-up distributed scheduler
- Need: schedule **millions of tasks/sec**, tasks as short as **a few ms**.
- Existing options fall short:
  - **Centralized** (Spark, CIEL, Dryad): locality, but **tens of ms** latency.
  - **Distributed** (work stealing/Cilk, Sparrow, Canary): high scale but they **ignore data locality**, **assume independent jobs**, or **assume the graph is known**.
- **Ray's design: a two-level hierarchical scheduler**, **global scheduler + per-node local schedulers** (Figure 6).
  1. Tasks are first submitted to the **local scheduler** of the node where they are created.
  2. The local scheduler runs them **locally unless**:
     - the node is **overloaded** (local queue exceeds a threshold), or
     - it **can't meet requirements** (e.g. no GPU).
  3. Otherwise it **forwards to the global scheduler**.
- Called **bottom-up** because scheduling is attempted **at the leaves first**.

**How the global scheduler chooses a node:**
1. Find nodes with **enough resources of the requested type**.
2. Among them pick the one with the **lowest estimated waiting time** =
   **(queue size x average task execution time) + (total size of remote inputs / average bandwidth)**.
3. Inputs: **queue sizes and resource availability via heartbeats**; **input locations and sizes from the GCS**; averages via **simple exponential averaging**.
4. Bottleneck? **Add more global scheduler replicas** sharing state via the GCS.

### 4.2.3 In-memory distributed object store
- Stores **inputs and outputs of every task**.
- Implemented with **shared memory** on each node, so **zero-copy sharing between tasks on the same node**.
- Data format: **Apache Arrow**.
- If inputs aren't local, they're **replicated to the local object store before execution**. Outputs are written locally. This **removes hot-object bottlenecks** and lets tasks read/write only local memory.
- Objects live **in memory**, **evicted to disk with LRU**.
- Only **immutable data**, so **no complex consistency protocols**.
- **Failure recovery = lineage re-execution** of whatever objects are needed (the GCS lineage covers **both stateless tasks and stateful actors**).
- **No distributed objects**: each object must **fit on one node**. Large matrices or trees are built at the application level as **collections of futures**.

### 4.2.4 Implementation
- Open source, UC Berkeley. **`pip install ray`**, fully integrated with Python.
- **About 40K lines of code: 72% C++ (system layer), 28% Python (application layer).**
- **GCS = one Redis instance per shard**, entirely **single-key operations**; tables **sharded by object and task IDs**; every shard **chain-replicated**.
- **Local and global schedulers:** event-driven, **single-threaded** processes. Local schedulers cache local object metadata, tasks waiting for inputs, and tasks ready for dispatch.
- Large objects are transferred by **striping across multiple TCP connections**.

### 4.3 Putting it together: `add(a, b)` end to end (Figure 7)

**(a) Executing a task remotely.** `a` lives on N1, `b` on N2; the driver is on N1.
| Step | What happens |
|---|---|
| 0 | `add()` is registered in the GCS (Function Table) and distributed to every worker |
| 1 | Driver submits `add(a, b)` to its **local scheduler** |
| 2 | Local scheduler **forwards to a global scheduler** (N1 could also have scheduled locally) |
| 3 | Global scheduler **looks up argument locations in the GCS** |
| 4 | It chooses **N2** (holds `b`) |
| 5 | N2's local scheduler checks its local object store for the arguments |
| 6 | `a` is missing, so it **looks up `a`'s location in the GCS** (N1) |
| 7 | N2's object store **replicates `a`** locally |
| 8 | Local scheduler invokes `add()` on a local worker |
| 9 | Worker reads args via **shared memory** |

**(b) Returning the result with `ray.get()` at N1.**
| Step | What happens |
|---|---|
| 1 | Driver checks the local object store for `c` (via future `id_c`) |
| 2 | Not there and **no GCS entry yet**, so N1's object store **registers a callback** with the Object Table |
| 3 | Meanwhile on N2, `add()` finishes and stores `c` in its local store |
| 4 | The **GCS gets an entry for `c`** |
| 5 | The GCS **triggers the callback** to N1 |
| 6 | N1 **replicates `c` from N2** |
| 7 | `ray.get()` returns `c` |

Many RPCs, but **in practice far fewer**: most tasks are scheduled locally and **GCS replies are cached**.

---

## 5. Pages 10-14: Evaluation

**Questions asked:** (1) Does Ray meet the latency, scalability and fault-tolerance requirements? (2) What overhead on distributed primitives like allreduce? (3) How does it compare to specialized systems for training, serving, simulation? (4) What does it give RL applications over custom systems?
**Setup:** all on **Amazon Web Services**; default **m4.16xlarge** (CPU) and **p3.16xlarge** (GPU) instances.

### 5.1 Microbenchmarks

#### Locality-aware placement (Fig. 8a)
- 1000 tasks with a random object dependency, scheduled onto one of two nodes.
- **Without locality awareness** (like actor methods): **1-2 orders of magnitude** more latency at **10-100 MB** inputs.
- **With locality-aware placement:** latency **stays flat regardless of input size**.
- Takeaway: **actors can't move computation to large remote objects, tasks can.** Shared object store lets you use **tasks for post-processing simulation actors' output**.

#### End-to-end scalability (Fig. 8b)
- Embarrassingly parallel workload of **empty tasks**, growing cluster size.
- **Near-perfect linear scaling.**
- **Over 1 million tasks/s at 60 nodes; over 1.8 million tasks/s at 100 nodes.**
- **100 million tasks in 54 seconds** at the rightmost point.
- Longer tasks reduce throughput proportionally, but scaling stays linear. (Real workloads may scale less due to dependencies.)
- Nodes 70, 80, 90 omitted due to cost.

#### Object store performance (Fig. 9)
- From a **single client** on a 16-core **m4.4xlarge**: **>15 GB/s write throughput** for large objects, **~18K IOPS** for small objects.
- Uses **8 threads** for objects > 0.5 MB, **1 thread** for small ones.
- Large objects: **memcpy dominates**. Small objects: overhead is **serialization and IPC** with the store.

#### GCS fault tolerance (Fig. 10a)
- A **lightweight chain replication layer on top of Redis**, aiming at strong consistency + low latency.
- Test: recording/reading tasks, **keys 25 bytes, values 512 bytes**, one in-flight request at a time.
- A chain member is killed at **t ≈ 4.2 s**, a new member joins, state transfer, back to **2-way replication**.
- **Max client-observed delay under 30 ms** (including detection and recovery).

#### GCS flushing (Fig. 10b)
- **50 million empty tasks** submitted sequentially.
- **Without flushing:** GCS memory grows linearly, hits capacity, **workload stalls and fails**.
- **With periodic flush to disk:** memory **capped at a user-set level**, and it **snapshots lineage to disk** for long-running applications.

#### Recovering from task failures (Fig. 11a)
- Linear chains of **100 ms tasks**, on m4.xlarge instances.
- Nodes removed at **25 s, 50 s, 100 s**; local schedulers **reconstruct earlier results** via GCS lineage.
- **Per-node throughput stays stable**; returns to original when nodes are added back.

#### Recovering from actor failures (Fig. 11b)
- Actor method calls are **stateful edges**, so the **same reconstruction mechanism** works.
- **User-defined checkpoint functions** bound reconstruction time.
- With checkpointing: **~500 methods re-executed vs ~10,000 without**.
- Test: at **t = 200 s**, **2 of 10 nodes** are killed, so **400 of 2000 actors** are recovered (t = 200-270 s).
- Future idea: let users **annotate methods that don't mutate state**.

#### Allreduce (Fig. 12)
- Ring allreduce [57] implemented **with Ray's API** on **16 nodes**.
- **100 MB in ~200 ms; 1 GB in ~1200 ms**, which **beats OpenMPI v1.10 by 1.5x and 2x**.
- Reason: Ray uses **multiple threads for network transfers** and exploits the **25 Gbps** links; OpenMPI sends/receives sequentially on one thread.
- For **small objects OpenMPI wins** (it switches to a lower-overhead algorithm), which Ray plans to add.
- **Scheduler ablation (12b):** a **few ms of added scheduling latency cuts performance almost 2x**. Systems with centralized schedulers (Spark, CIEL) have **tens of ms** overhead, making this impractical. Also the number of tasks in ring reduce **scales quadratically** with participants.

### 5.2 Building blocks (each workload in isolation)

#### 5.2.1 Distributed training (Fig. 13)
- **Synchronous data-parallel SGD**; **actors = model replicas**; weights synced via **allreduce or parameter server**, both written on Ray's API.
- Compared with **Horovod+TF** and **distributed TF**, **same TensorFlow model (ResNet-101)** and synthetic data, so only **Ray's overhead** is measured.
- Setup: **p3.16xl**, **V100 GPUs** (4 to 64), 25 Gbps Ethernet, 4 GPUs per node; **TF 1.8, OpenMPI 3.0, NCCL2**.
- Result: **Ray matches Horovod and is within 10% of distributed TensorFlow** (distributed_replicated mode).
- Key optimization: **pipelining gradient computation, transfer and summation** inside one iteration, using a **custom TensorFlow operator that writes tensors straight to Ray's object store**.
- Per iteration: replicas compute gradients in parallel, send to a **sharded parameter server**, then read the summed gradients back.

#### 5.2.2 Serving (Table 3)
- Ray targets **embedded serving**: policies serving **simulators inside the same dynamic task graph**. Clipper serves **external clients**.
- Compared a **Ray actor serving a policy** vs **Clipper over REST**, client and server **co-located** on a p3.8xlarge.

| System | Small input (4 KB states, small FC net, 5 ms) | Larger input (100 KB states, residual net, 10 ms) |
|---|---|---|
| **Clipper** | 4400 ± 15 states/s | 290 ± 1.3 states/s |
| **Ray** | 6200 ± 21 states/s | **6900 ± 150 states/s** |

- Batches of 64. Ray wins thanks to **low-overhead serialization and shared memory**. (The text claims an order-of-magnitude advantage for the case with the large input; the table shows it is the larger-input column where the gap is biggest.)

#### 5.2.3 Simulation (Table 4)
- RL simulators return **variable-length** results that must be used **as soon as available**, which is hard for **BSP** systems.
- Compared **MPI (3n simulation runs on n cores in 3 rounds with a global barrier)** vs **Ray (the same 3n tasks, results gathered asynchronously)** on OpenAI Gym **Pendulum-v0**.

| System | 1 CPU | 16 CPUs | 256 CPUs |
|---|---|---|---|
| MPI, bulk synchronous | 22.6K | 208K | 2.16M |
| Ray, asynchronous tasks | 22.3K | 290K | **4.03M** |

- Timesteps per second. **Ray gets up to 1.8x** the throughput. (Footnote: experts *can* use MPI async primitives, at the cost of program complexity.)

### 5.3 RL applications

The claim: with Ray's flexible model you **match or beat custom systems** because application-level optimizations are **easy to express** and **transparently supported** by the dynamic task graph engine.

#### 5.3.1 Evolution Strategies (ES) (Fig. 14a)
- Compared with the **reference ES implementation [49]**, built on **Redis for messaging and low-level multiprocessing for data sharing**.
- ES broadcasts a new policy to workers and aggregates **~10,000 tasks** per iteration (each **10-1000 simulation steps**).
- **Ray scales to 8192 cores**; each **doubling of cores gives a 1.6x average speedup**.
- The special-purpose system **fails to finish at 2048 cores** (text; the figure caption says it failed beyond 1024) because work exceeds the **driver's processing capacity**.
- Ray uses an **aggregation tree of actors**: **median 3.7 minutes, more than twice as fast as the best published result (10 minutes)**.
- **Only 7 lines of code changed** to parallelize the serial version. The reference had **hundreds of lines** just for communication.
- Task: reach a score of **6000 on Humanoid-v1**.

#### 5.3.2 Proximal Policy Optimization (PPO) (Fig. 14b)
- Compared with a **highly optimized OpenMPI reference [5] (OpenAI Baselines)**.
- Algorithm: **asynchronous scatter-gather**; new tasks go to simulation actors as they return rollouts. **320,000 simulation steps** per round (10-1000 steps per task); policy update = **20 SGD steps, batch size 32,768**; model about **350 KB**.
- Ran on **p2.16xlarge (GPU)** and **m4.16xlarge (CPU)**.
- **Ray beats the MPI version in all experiments with a fraction of the GPUs.** MPI needed **1 GPU per 8 CPUs**; Ray needed **at most 8 GPUs**, never more than 1 per 8 CPUs.
- Why: Ray is **heterogeneity-aware** (resource needs expressed per task/actor), can use **TensorFlow's single-process multi-GPU** support, and **pin objects in GPU memory**. Hard to port to MPI because rollouts must be **gathered asynchronously to one GPU process**. (The reference had two separate PPO versions, one for MPI clusters and one single-node GPU version.)
- **Cost:** **4.5x cheaper** from heterogeneity (CPU-only tasks go on cheap high-CPU instances), and **18x cheaper** assuming **4x cheaper spot instances**, enabled by **fault tolerance + resource-aware scheduling**. MPI symmetric architectures need identical resources and **on-demand** instances.

---

## 6. Pages 14-15: Related Work

| Area | Systems | How Ray differs |
|---|---|---|
| **Dynamic task graphs** | **CIEL, Dask** | All three have nested tasks + futures. Ray adds **(1) actors** (keep model data collocated with compute) and **(2) a fully distributed, decoupled control plane and scheduler** (no single master with all metadata) |
| **Dataflow** | MapReduce, Spark, Dryad, Naiad | **BSP** assumes tasks in a stage do the same work for about the same time. Dryad lacks **dynamic graphs**. Naiad has only **static graphs**. None has **actors** or a **scalable control plane/scheduler** |
| **ML frameworks** | TensorFlow, MXNet, TF Fold, OpenMPI | Great for **static DAGs of linear algebra**, limited for coupling with **simulation and serving**; modifying the DAG **during execution** is not fully supported. MPI is **hard to program** and forces **explicit fault tolerance** |
| **Actor systems** | **Orleans, Akka**, Erlang, CAF | Less support for **recovery from data loss**. Orleans needs **explicit checkpointing**; stateless Orleans actors have **no lineage**; Akka lacks efficient fault tolerance for **stateless tasks**. Message delivery: Orleans **at-least-once**, Akka **at-most-once**, Ray **exactly-once** (each call logged in GCS, args/results immutable) |
| **Control plane / scheduling** | SDNs, GFS, Omega, BOOM, Sparrow, Mesos, Canary, Cilk | Ray **decouples control-plane storage from logic**; adds **global schedulers on top of Omega-style shared state**; targets **ms-level** scheduling; Sparrow's schedulers act independently; Mesos' top level schedules **frameworks not tasks**; Canary can't do **dynamic graphs**; Cilk is hard to extend to **locality and heterogeneity** |

**Dask comparison with numbers:**
- Ray allreduce at peak (100 MB, 16 nodes) = **32 rounds of 16 tasks in 200 ms**.
- Dask reports max scheduler throughput of **3k tasks/s on 512 cores**, so each allreduce round would pay **~5 ms scheduling delay**, up to **2x worse** completion time.
- Even a decentralized scheduler that holds control info on the critical path adds **an extra round trip per round of allreduce**.

---

## 7. Page 15: Discussion and Experiences

- **History:** started **two years earlier as a Spark library** for distributed training and simulation. BSP inflexibility, **high per-task overhead** and **no actors** led to a new system. Released **about a year earlier**; **hundreds of users**, several companies in production.
- **API:** deliberately **minimal**. Started with tasks, then added **`wait()`** (heterogeneous rollouts) and **actors** (third-party simulators + amortizing expensive initialization). Implemented **A3C, PPO, DQN, ES, DDPG, Ape-X**, typically in **a few tens of lines**. May add **higher-level primitives and libraries**.
- **Limitations:**
  - Generality makes **specialized optimizations hard**; scheduling happens **without full graph knowledge**.
  - **Lineage per task needs garbage collection** to bound GCS storage (under development).
- **Is fault tolerance really needed for AI?** Answer: **yes**, because:
  1. Ignoring failures makes apps **harder to write and reason about**.
  2. **Deterministic replay simplifies debugging** of stochastic algorithms.
  3. It **saves money** by allowing **spot instances**.
  Overhead found to be **minimal** for target workloads.
- **GCS:** simplified development and debugging (query the **entire system state**), powers the **timeline visualization tool**, and enabled scaling by **adding shards** and **adding global-scheduler replicas**. The authors predict **centralizing control state will be a key design component of future distributed systems**.

---

## 8. Page 15: Conclusion (Authors' Own Summary)

1. **No general-purpose system** efficiently supports the **tight loop of training, serving and simulation**.
2. Ray **unifies task-parallel and actor programming in a single dynamic task graph**.
3. The architecture is enabled by the **Global Control Store** and the **bottom-up distributed scheduler**.
4. It delivers **flexibility, high throughput and low latency** at once, important for AI workloads diverse in **resources, duration and functionality**.
5. Evaluation shows **linear scalability to 1.8 million tasks/s**, **transparent fault tolerance**, and **substantial performance gains on contemporary RL workloads**.

**Acknowledgments:** reviewers and shepherd **Miguel Castro**.

---

## 9. Quick Revision Sheet

### Key terms

| Term | One-line meaning |
|---|---|
| **Reinforcement learning (RL)** | Learning a policy from delayed, limited feedback while interacting with an environment |
| **Policy** | Mapping from environment state to action |
| **Trajectory / rollout** | Sequence of (state, reward) produced by running a policy |
| **Task** | Execution of a **stateless** remote function; returns a future |
| **Actor** | **Stateful** remote object whose methods run serially |
| **Future** | Placeholder for a result not yet computed (`f.remote()` returns it) |
| **`ray.get`** | Blocking fetch of values for futures |
| **`ray.wait`** | Return the first k completed futures (or on timeout) |
| **Dynamic task graph** | Graph of tasks/objects that grows during execution |
| **Data / control / stateful edge** | Data dependency / nested-call dependency / ordering between methods on one actor |
| **Lineage** | Record of how an object was produced; used to **re-execute** for recovery |
| **Driver** | Process running the user program |
| **Worker** | Stateless process executing tasks |
| **GCS (Global Control Store)** | Sharded, chain-replicated key-value store with pub-sub holding **all control state** |
| **Chain replication** | Replication scheme giving strong consistency and high throughput |
| **Local scheduler** | Per-node scheduler; tries to run tasks locally first |
| **Global scheduler** | Handles tasks the local scheduler forwards; picks node with lowest estimated wait |
| **Bottom-up scheduling** | Submit at the leaves (local), escalate only if needed |
| **Object store** | Per-node, shared-memory, Apache Arrow, immutable objects, LRU eviction to disk |
| **BSP** | Bulk-synchronous parallel (MapReduce, Spark): barriers between stages |
| **Allreduce** | Collective op that aggregates data across all workers |
| **Parameter server** | Shared model state that workers push gradients to and pull weights from |
| **ES / PPO** | Evolution Strategies / Proximal Policy Optimization (RL algorithms) |
| **Embedded serving** | Policy serving inside the same app/task graph as the simulators |

### All the numbers in the paper

| Item | Value |
|---|---|
| Required cluster rate (footnote) | 5 ms tasks, 200 nodes x 32 cores = **1.28M tasks/s** |
| Peak scalability | **>1M tasks/s at 60 nodes; >1.8M tasks/s at 100 nodes** |
| Big run | **100 million tasks in 54 s** |
| Object store | **>15 GB/s** large objects; **~18K IOPS** small (m4.4xlarge, 16 cores) |
| GCS reconfiguration delay | **< 30 ms** |
| GCS microbenchmark sizes | keys **25 B**, values **512 B** |
| GCS flush test | **50 million** no-op tasks |
| Actor recovery | **~500 vs ~10,000** re-executed methods (checkpoint vs none) |
| Actor failure test | kill 2 of 10 nodes, **400 of 2000** actors recovered |
| Allreduce (16 nodes) | **100 MB ~200 ms; 1 GB ~1200 ms**; **1.5x / 2x** faster than OpenMPI 1.10 |
| Scheduler latency sensitivity | few ms extra gives **~2x** slowdown in allreduce |
| Training | Matches **Horovod**, within **10%** of distributed TF (ResNet-101, up to 64 V100s) |
| Serving | Ray **6200 / 6900** vs Clipper **4400 / 290** states/s |
| Simulation | Up to **1.8x** over MPI; **4.03M vs 2.16M** timesteps/s at 256 CPUs |
| ES | Scales to **8192 cores**, **1.6x** per doubling, **3.7 min** vs **10 min** best published; **7 lines** changed |
| PPO | Fewer GPUs (max 8 vs 1 per 8 CPUs), **4.5x** cheaper, **18x** with spot instances |
| Code size | **~40K LoC**, **72% C++ / 28% Python** |
| Dask throughput cited | **3k tasks/s on 512 cores** |

### Five big ideas of the paper
1. **One API, two abstractions:** stateless **tasks** (fine-grained balancing, locality, easy recovery) and stateful **actors** (efficient small updates, wrap simulators and parameter servers), in one dynamic task graph.
2. **The GCS:** put **all control state** (object table, task table, function table, events/lineage) in a **sharded, chain-replicated** store, so **every other component is stateless** and scales/restarts independently.
3. **Bottom-up scheduling:** schedule **locally first**, escalate to a **replicable global scheduler** only when overloaded or constrained, giving **ms-level** latency at **millions of tasks/s**.
4. **Lineage-based fault tolerance:** immutable objects + stateless tasks + stateful edges mean **re-execute to recover**, for both tasks and actors (checkpoints bound actor recovery).
5. **Generality beats one-offs:** because the model is flexible (`wait`, nested tasks, resource tags), RL apps **match or beat custom systems** with far less code.

---

## 10. Self-Test Questions

1. Why do RL applications need training, serving and simulation in a single system?
2. List the three systems requirements the paper derives from RL.
3. Why can't existing BSP, task-parallel, DL and serving systems be stitched together?
4. What is the difference between a task and an actor? Give one advantage of each.
5. What do `f.remote()`, `ray.get()` and `ray.wait()` do, and which ones block?
6. What are the three extensions to the basic task API, and why is nesting important for scalability?
7. Name the three types of edges in Ray's computation graph.
8. Why are stateful edges needed?
9. What is the GCS, and what two problems does it solve?
10. What does "all other components are stateless" buy you?
11. Describe the bottom-up scheduler: when does a local scheduler forward a task?
12. How does the global scheduler estimate waiting time for a node?
13. Why does the object store hold only immutable data, and how are lost objects recovered?
14. Walk through the 9 steps of `add.remote(a, b)` when `a` is on N1 and `b` is on N2.
15. Why did Ray beat OpenMPI on large-object allreduce, and why does OpenMPI win on small ones?
16. What do the actor-reconstruction numbers (500 vs 10k) show?
17. Why did the ES reference implementation fail at scale while Ray didn't?
18. Why is Ray's PPO cheaper by 4.5x, and 18x with spot instances?
19. Name two things Ray explicitly is *not* a replacement for.
20. According to the authors, why does fault tolerance matter for AI even though algorithms are statistical?

<details>
<summary>Answers</summary>

1. In RL the three are **tightly coupled with stringent latency requirements**: simulation produces trajectories, training updates the policy, and serving the policy is needed inside simulation. Moving data between separate systems would be **prohibitively slow**.
2. **Fine-grained, heterogeneous computations** (ms to hours; CPUs/GPUs), a **flexible computation model** (stateless + stateful), **dynamic execution** (order and follow-up work depend on results).
3. The components are **tightly coupled**, so the **data movement and latency between systems** is prohibitive. Hence one-off systems that push scheduling, fault tolerance and data movement onto each application.
4. A **task** is a stateless remote function. Advantages: **fine-grained load balancing, locality, cheap recovery**. An **actor** is a stateful process with serially executed methods. Advantages: **efficient small updates, parameter servers, GPU-resident state, wrapping simulators**.
5. `f.remote()` submits a task and **returns a future immediately (non-blocking)**. `ray.get()` **blocks** until values are ready. `ray.wait()` returns the first **k** completed futures or on **timeout** (blocks until then). Actor creation and method calls are non-blocking.
6. **`ray.wait()`** for the first k results, **resource requirements** per task/actor, **nested remote functions**. Nesting lets **many processes submit tasks in a distributed fashion** rather than a single driver.
7. **Data edges, control edges, stateful edges.**
8. They capture the **implicit dependency between successive method calls on one actor's state**, embedding actors in the stateless graph and letting Ray **track lineage and reconstruct** actor-produced data.
9. A **sharded, chain-replicated key-value store with pub-sub** holding all control state. It (a) **decouples durable lineage storage** from other components so it scales, and (b) keeps **object metadata out of the scheduler**, taking the scheduler off the critical path and decoupling **task dispatch from task scheduling**.
10. **Simple fault tolerance** (restart and read state from the GCS), **independent scaling** of schedulers and object stores, and **easy debugging/profiling tools**.
11. Tasks go to the local scheduler first. It forwards to the global scheduler only if the **local queue exceeds a threshold** (overloaded) or it **cannot satisfy the task's requirements** (e.g. no GPU).
12. For each candidate node with enough resources: **queue size x average task execution time + total remote input size / average bandwidth**. It picks the lowest. Averages use exponential averaging; queue/resource info comes from heartbeats and input info from the GCS.
13. Immutability **avoids consistency protocols** and simplifies fault tolerance. Lost objects are rebuilt by **lineage re-execution**.
14. 0 register function; 1 driver submits to local scheduler; 2 forward to global scheduler; 3 look up arg locations in GCS; 4 pick N2; 5 N2's local scheduler checks its store; 6 look up `a` in GCS; 7 replicate `a` to N2; 8 invoke `add()` on a local worker; 9 read args via shared memory.
15. Ray uses **multiple threads for network transfers** to use the 25 Gbps links; OpenMPI uses a **single thread** sequentially. For small objects OpenMPI switches to a **lower-overhead algorithm** that Ray hasn't implemented yet.
16. **User-defined checkpointing bounds recovery time**: only ~500 methods are re-executed instead of ~10,000 after losing nodes.
17. The reference system's **driver became the bottleneck** (work exceeded its processing capacity). Ray used an **aggregation tree of actors**, easy via nested tasks and actors.
18. Ray is **heterogeneity-aware**: CPU-only tasks run on cheap high-CPU machines, needing fewer GPUs (**4.5x**). With **fault tolerance** enabling **spot instances (4x cheaper)**, total **18x**. MPI needs symmetric nodes and on-demand instances.
19. **Serving systems** (Clipper, TF Serving) and **generic data-parallel frameworks** (Spark; lacks straggler mitigation, query optimization).
20. Ignoring failures makes apps **harder to write and reason about**, **deterministic replay eases debugging** of stochastic algorithms, and it **saves money** via spot instances, all at minimal overhead.

</details>

---

## 11. Practice Code (Modern Python 3 / Current Ray)

> **Modern notes (differences from the 2018 paper):**
> - What the paper calls **futures** are now called **object refs** (`ObjectRef`). `ray.get`, `ray.wait`, `@ray.remote` work the same way.
> - Today `ray.wait` is written `ray.wait(refs, num_returns=k, timeout=...)` and returns **(ready, not_ready)**.
> - You normally start with **`ray.init()`**, and `ray.put(x)` stores an object in the object store explicitly.
> - `num_gpus` only schedules if the cluster actually has GPUs, so the code below uses CPUs so it runs on a laptop.

```python
import time
import numpy as np
import ray

ray.init()   # starts a local "cluster" (driver + workers + object store + GCS)

# 1. Task: stateless remote function -> returns a future (ObjectRef) immediately
@ray.remote
def square(x):
    time.sleep(0.1)
    return x * x

refs = [square.remote(i) for i in range(8)]   # non-blocking, runs in parallel
print(ray.get(refs))                          # blocking: [0, 1, 4, ..., 49]

# 2. Futures as arguments: dependencies without waiting (task graph)
@ray.remote
def add(a, b):
    return a + b

c = add.remote(square.remote(3), square.remote(4))   # 9 + 16
print(ray.get(c))                                    # 25

# 3. ray.wait: take the first k results (heterogeneous durations)
@ray.remote
def work(sec):
    time.sleep(sec)
    return sec

pending = [work.remote(s) for s in (3, 0.2, 1, 0.1)]
ready, not_ready = ray.wait(pending, num_returns=2, timeout=5)
print(ray.get(ready))       # the two fastest, without waiting for the 3 s task

# 4. Actor: stateful, methods run serially (like a parameter server)
@ray.remote
class ParameterServer:
    def __init__(self, dim):
        self.w = np.zeros(dim)
    def apply_gradients(self, *grads):
        self.w += sum(grads)
        return self.w
    def get_weights(self):
        return self.w

ps = ParameterServer.remote(4)
grads = [np.ones(4) * i for i in range(3)]
ps.apply_gradients.remote(*grads)
print(ray.get(ps.get_weights.remote()))    # [3. 3. 3. 3.]

# 5. The paper's Figure 3: simulator actors + policy update
@ray.remote
class Simulator:
    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)      # stands in for the environment
    def rollout(self, policy, num_steps):
        obs, traj = 0.0, []
        for _ in range(num_steps):
            action = policy * obs + self.rng.normal()
            obs = obs + 0.1 * action
            traj.append(obs)
        return traj

@ray.remote
def update_policy(policy, *rollouts):
    return policy + 0.01 * np.mean([np.mean(r) for r in rollouts])

@ray.remote
def train_policy(steps=20):                          # nested tasks: a task that launches tasks
    policy_id = ray.put(0.0)
    sims = [Simulator.remote(i) for i in range(4)]
    for _ in range(steps):
        rollout_ids = [s.rollout.remote(policy_id, 50) for s in sims]
        policy_id = update_policy.remote(policy_id, *rollout_ids)
    return ray.get(policy_id)

print(ray.get(train_policy.remote()))

# 6. Resource requirements (heterogeneity)
@ray.remote(num_cpus=2)
def heavy():
    return "needs 2 CPUs"
# @ray.remote(num_gpus=1)  # would be placed only on a GPU node

# 7. Object store: put once, share by reference (zero-copy for numpy on one node)
big = np.random.rand(10_000_000)
big_ref = ray.put(big)

@ray.remote
def total(x):
    return float(x.sum())

print(ray.get([total.remote(big_ref) for _ in range(4)]))   # one copy, many readers

# 8. Fault tolerance knobs
@ray.remote(max_retries=3)                 # tasks: re-execute (lineage) on worker failure
def flaky(x):
    return x + 1

@ray.remote(max_restarts=2, max_task_retries=2)   # actors: restart (state lost unless checkpointed)
class Counter:
    def __init__(self):
        self.n = 0
    def inc(self):
        self.n += 1
        return self.n

# 9. Locality / scalability demo: lots of tiny tasks
@ray.remote
def noop():
    return 1

t = time.time()
ray.get([noop.remote() for _ in range(20_000)])
print(f"20k tiny tasks: {time.time() - t:.2f}s")

ray.shutdown()
```

---

*Notes prepared from "Ray: A Distributed Framework for Emerging AI Applications" (Moritz, Nishihara, Wang, Tumanov, Liaw, Liang, Elibol, Yang, Paul, Jordan, Stoica, OSDI '18, pp. 561-577). Notes follow the same structure as the earlier ones. Code in the practice section is updated for modern Ray and Python 3; the paper's own listing is shown in Section 3.2.*
