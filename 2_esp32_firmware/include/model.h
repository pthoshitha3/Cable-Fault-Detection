#pragma once
#include <cstdarg>
namespace Eloquent {
    namespace ML {
        namespace Port {
            class RandomForest {
                public:
                    /**
                    * Predict class for features vector
                    */
                    int predict(float *x) {
                        uint8_t votes[4] = { 0 };
                        // tree #1
                        if (x[1] <= 0.1993499994277954) {
                            if (x[0] <= 0.494499996304512) {
                                votes[0] += 1;
                            }

                            else {
                                votes[1] += 1;
                            }
                        }

                        else {
                            if (x[2] <= 999.5) {
                                votes[2] += 1;
                            }

                            else {
                                votes[3] += 1;
                            }
                        }

                        // tree #2
                        if (x[2] <= 297.6000061035156) {
                            votes[0] += 1;
                        }

                        else {
                            if (x[2] <= 599.5) {
                                votes[1] += 1;
                            }

                            else {
                                if (x[0] <= 0.8449999988079071) {
                                    votes[2] += 1;
                                }

                                else {
                                    votes[3] += 1;
                                }
                            }
                        }

                        // tree #3
                        if (x[0] <= 0.8479999899864197) {
                            if (x[1] <= 0.1993499994277954) {
                                if (x[1] <= 0.050049999728798866) {
                                    votes[0] += 1;
                                }

                                else {
                                    votes[1] += 1;
                                }
                            }

                            else {
                                votes[2] += 1;
                            }
                        }

                        else {
                            votes[3] += 1;
                        }

                        // tree #4
                        if (x[2] <= 298.3999938964844) {
                            votes[0] += 1;
                        }

                        else {
                            if (x[0] <= 0.8449999988079071) {
                                if (x[1] <= 0.19950000196695328) {
                                    votes[1] += 1;
                                }

                                else {
                                    votes[2] += 1;
                                }
                            }

                            else {
                                votes[3] += 1;
                            }
                        }

                        // tree #5
                        if (x[1] <= 0.20125000178813934) {
                            if (x[2] <= 299.25) {
                                votes[0] += 1;
                            }

                            else {
                                votes[1] += 1;
                            }
                        }

                        else {
                            if (x[1] <= 0.5001500099897385) {
                                votes[2] += 1;
                            }

                            else {
                                votes[3] += 1;
                            }
                        }

                        // tree #6
                        if (x[2] <= 999.25) {
                            if (x[0] <= 0.6949999928474426) {
                                if (x[0] <= 0.4949999898672104) {
                                    votes[0] += 1;
                                }

                                else {
                                    votes[1] += 1;
                                }
                            }

                            else {
                                votes[2] += 1;
                            }
                        }

                        else {
                            votes[3] += 1;
                        }

                        // tree #7
                        if (x[0] <= 0.6949999928474426) {
                            if (x[0] <= 0.49549999833106995) {
                                votes[0] += 1;
                            }

                            else {
                                votes[1] += 1;
                            }
                        }

                        else {
                            if (x[1] <= 0.501350000500679) {
                                votes[2] += 1;
                            }

                            else {
                                votes[3] += 1;
                            }
                        }

                        // tree #8
                        if (x[0] <= 0.49549999833106995) {
                            votes[0] += 1;
                        }

                        else {
                            if (x[1] <= 0.5018000155687332) {
                                if (x[1] <= 0.20125000178813934) {
                                    votes[1] += 1;
                                }

                                else {
                                    votes[2] += 1;
                                }
                            }

                            else {
                                votes[3] += 1;
                            }
                        }

                        // tree #9
                        if (x[0] <= 0.6949999928474426) {
                            if (x[2] <= 299.3500061035156) {
                                votes[0] += 1;
                            }

                            else {
                                votes[1] += 1;
                            }
                        }

                        else {
                            if (x[1] <= 0.5001500099897385) {
                                votes[2] += 1;
                            }

                            else {
                                votes[3] += 1;
                            }
                        }

                        // tree #10
                        if (x[1] <= 0.050049999728798866) {
                            votes[0] += 1;
                        }

                        else {
                            if (x[1] <= 0.49970000982284546) {
                                if (x[2] <= 600.5) {
                                    votes[1] += 1;
                                }

                                else {
                                    votes[2] += 1;
                                }
                            }

                            else {
                                votes[3] += 1;
                            }
                        }

                        // return argmax of votes
                        uint8_t classIdx = 0;
                        float maxVotes = votes[0];

                        for (uint8_t i = 1; i < 4; i++) {
                            if (votes[i] > maxVotes) {
                                classIdx = i;
                                maxVotes = votes[i];
                            }
                        }

                        return classIdx;
                    }

                protected:
                };
            }
        }
    }