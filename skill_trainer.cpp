/**
 * C++ Skill Improvement & Algorithm Trainer
 * Interactive console program designed to test and sharpen C++ and problem-solving skills.
 * Enhanced with advanced challenges (Graph BFS, Dynamic Programming) and score persistence.
 */

#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <numeric>
#include <fstream>

struct Challenge {
    std::string title;
    std::string description;
    std::string hint;
    int difficulty; // 1 to 5
};

void showBanner() {
    std::cout << "==================================================\n";
    std::cout << "      C++ SKILL IMPROVEMENT & ALGORITHM TRAINER   \n";
    std::cout << "==================================================\n";
}

std::string getRank(int score) {
    if (score < 50) return "Novice C++ Apprentice";
    if (score < 120) return "Adept Algorithm Engineer";
    if (score < 250) return "Expert Systems Developer";
    return "Master Software Architect";
}

int main() {
    showBanner();

    std::vector<Challenge> challenges = {
        {
            "1. Two Sum Algorithm",
            "Given an array of integers and a target sum, find indices of the two numbers such that they add up to target.",
            "Hint: Use a hash map (std::unordered_map) for O(n) time complexity.",
            2
        },
        {
            "2. Palindrome Checker",
            "Write a function to check if a given string is a palindrome, ignoring non-alphanumeric characters and case.",
            "Hint: Use two pointers moving from both ends towards the center, or std::transform and std::reverse.",
            1
        },
        {
            "3. Balanced Parentheses",
            "Given a string containing '(', ')', '{', '}', '[' and ']', determine if the input string is valid.",
            "Hint: Use a std::stack to match opening and closing brackets.",
            3
        },
        {
            "4. LRU Cache Implementation",
            "Design and implement a data structure for Least Recently Used (LRU) cache with O(1) average time complexity for get and put.",
            "Hint: Combine std::unordered_map with std::list.",
            5
        },
        {
            "5. Graph Breadth-First Search (BFS)",
            "Implement BFS traversal on an adjacency list graph to find the shortest path between two nodes.",
            "Hint: Use std::queue for frontier management and a visited tracking vector/set.",
            4
        },
        {
            "6. 0/1 Knapsack Dynamic Programming",
            "Given weights and values of items, put these items in a knapsack of capacity W to get the maximum total value.",
            "Hint: Use a 2D or 1D DP table where dp[i][w] = max(val[i-1] + dp[i-1][w-wt[i-1]], dp[i-1][w]).",
            5
        }
    };

    int score = 0;
    int choice = 0;

    do {
        std::cout << "\n--- Available Challenges ---\n";
        for (const auto& c : challenges) {
            std::cout << c.title << " [Difficulty: " << c.difficulty << "/5]\n";
        }
        std::cout << "0. Exit Trainer\n";
        std::cout << "\nCurrent XP: " << score << " | Rank: " << getRank(score) << "\n";
        std::cout << "\nSelect a challenge (0-" << challenges.size() << "): ";
        std::cin >> choice;

        if (choice >= 1 && choice <= static_cast<int>(challenges.size())) {
            const auto& selected = challenges[choice - 1];
            std::cout << "\n----------------------------------------\n";
            std::cout << "Challenge: " << selected.title << "\n";
            std::cout << "Description: " << selected.description << "\n";
            std::cout << "----------------------------------------\n";

            char action;
            std::cout << "Do you want the [H]int, [S]olve explanation, or [B]ack? (h/s/b): ";
            std::cin >> action;

            if (action == 'h' || action == 'H') {
                std::cout << "\n💡 Hint: " << selected.hint << "\n";
            } else if (action == 's' || action == 'S') {
                std::cout << "\n📖 Solution Approach & Best Practices:\n";
                std::cout << "- Write unit tests using assert or Google Test.\n";
                std::cout << "- Analyze time and space complexity (Big-O notation).\n";
                std::cout << "- Practice writing clean, RAII-compliant C++ code with smart pointers.\n";
                score += selected.difficulty * 15;
                std::cout << "🌟 Earned " << (selected.difficulty * 15) << " XP! Total Score: " << score << "\n";
            }
        } else if (choice != 0) {
            std::cout << "Invalid choice. Please try again.\n";
        }

    } while (choice != 0);

    // Save score to persistent file
    std::ofstream scoreFile("skill_score.json");
    if (scoreFile.is_open()) {
        scoreFile << "{\n  \"finalScore\": " << score << ",\n  \"rank\": \"" << getRank(score) << "\",\n  \"timestamp\": \"" << __DATE__ << " " << __TIME__ << "\"\n}\n";
        scoreFile.close();
    }

    std::cout << "\nTraining session completed. Final Score: " << score << " XP (" << getRank(score) << "). Saved to skill_score.json. Keep practicing!\n";
    return 0;
}
