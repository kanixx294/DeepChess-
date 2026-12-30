// Deep Chess - Week 3: a bot that solves mate-in-N puzzles.
//
// Fill in the parts marked TODO. Leave main() alone: tester.py depends on it.
//
// Build:  g++ -std=c++17 -O2 chess.cpp -o chessbot
// Run:    ./chessbot "<FEN>" <mateIn>
#include <cstdint>
#include <iostream>
#include <string>

#include "chess.hpp"

using namespace chess;

class Engine {
public:
    // Return the move that forces checkmate within `mateIn` of YOUR moves,
    // however the opponent replies. board.sideToMove() is your side.
    Move findBestMove(Board& board, int mateIn) {
        nodes_ = 0;

        // TODO 1: generate all legal moves.
        //     Movelist moves;
        //     movegen::legalmoves(moves, board);
        // TODO 2: try each one and return the first that forces mate.
        //     board.makeMove(move);  ...search...  board.unmakeMove(move);

        (void)board;
        (void)mateIn;
        return Move(Move::NO_MOVE);
    }

    std::uint64_t nodes() const { return nodes_; }

private:
    std::uint64_t nodes_ = 0;  // count positions searched, to measure speed-ups

    // TODO 3: opponent to move. True only if EVERY reply still gets mated
    // within `movesLeft` of your moves. Careful: no legal moves means
    // checkmate only if board.inCheck(); otherwise it is stalemate.
    bool allRepliesLose(Board& board, int movesLeft) {
        (void)board;
        (void)movesLeft;
        return false;
    }

    // TODO 4: you to move. True if SOME move forces mate within `movesLeft`.
    bool canForceMate(Board& board, int movesLeft) {
        (void)board;
        (void)movesLeft;
        return false;
    }

    // Speed-up ideas once everything passes:
    //   * try checks and captures first (move ordering)
    //   * on your last move, only a check can be mate
    //   * cache results by board.hash() and movesLeft (transposition table)
};

// ----------------------------------------------------------------------------
// Provided code: do not change. Only the move may be printed to std::cout.
// Use std::cerr for your own debug messages.
// ----------------------------------------------------------------------------
int main(int argc, char** argv) {
    if (argc != 3) {
        std::cerr << "usage: " << argv[0] << " \"<FEN>\" <mateIn>\n";
        return 1;
    }
    Board board{std::string(argv[1])};
    Engine engine;
    Move best = engine.findBestMove(board, std::stoi(argv[2]));

    std::cerr << "nodes: " << engine.nodes() << "\n";
    std::cout << (best == Move(Move::NO_MOVE) ? std::string("0000") : uci::moveToUci(best)) << std::endl;
    return 0;
}
