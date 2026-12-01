package com.thealgorithms.scheduling;

import java.util.HashMap;
import java.util.Map;

/**
 * FairShareScheduling allocates CPU resources equally among users or groups
 * instead of individual tasks. Each group gets a proportional share,
 * preventing resource hogging by a single user's processes.
 *
 * Use Case: Multi-user systems where users submit multiple tasks simultaneously,
 * such as cloud environments.
 *
 * @author Hardvan
 */
public final class FairShareScheduling {

    static class User {
        String name;
        int allocatedResources;
        int totalWeight;

        User(String name) {
            this.name = name;
            this.allocatedResources = 0;
            this.totalWeight = 0;
        }

        /**
         * Adds {@code weight} to this user's accumulated weight; nothing else is modified
         * ({@code name} and {@code allocatedResources} stay unchanged, and no external state is used).
         *
         * <p>Contract and boundaries:
         * <ul>
         *   <li>Valid boundaries: {@code 0} (no-op on {@code totalWeight}) and {@link Integer#MAX_VALUE}.</li>
         *   <li>Valid interior: positive {@code int} weights accumulated via 32-bit signed {@code +=}.</li>
         *   <li>Unguarded / unsupported: negative weights and 32-bit {@code int} overflow wrap-around
         *       are not rejected by {@code addWeight}; non-{@code int} arguments are rejected by the Java
         *       type signature.</li>
         * </ul>
         *
         * <p>Representative result: a new user has {@code totalWeight} {@code 0}; after
         * {@code addWeight(3)} and {@code addWeight(4)} the {@code totalWeight} is {@code 7}
         * ({@code allocatedResources} stays {@code 0} until resources are allocated).
         *
         * @param weight the weight to add
         */
        void addWeight(int weight) {
            this.totalWeight += weight;
        }
    }

    private final Map<String, User> users; // username -> User

    public FairShareScheduling() {
        users = new HashMap<>();
    }

    public void addUser(String userName) {
        users.putIfAbsent(userName, new User(userName));
    }

    public void addTask(String userName, int weight) {
        User user = users.get(userName);
        if (user != null) {
            user.addWeight(weight);
        }
    }

    public void allocateResources(int totalResources) {
        int totalWeights = users.values().stream().mapToInt(user -> user.totalWeight).sum();
        for (User user : users.values()) {
            user.allocatedResources = (int) ((double) user.totalWeight / totalWeights * totalResources);
        }
    }

    public Map<String, Integer> getAllocatedResources() {
        Map<String, Integer> allocation = new HashMap<>();
        for (User user : users.values()) {
            allocation.put(user.name, user.allocatedResources);
        }
        return allocation;
    }
}
